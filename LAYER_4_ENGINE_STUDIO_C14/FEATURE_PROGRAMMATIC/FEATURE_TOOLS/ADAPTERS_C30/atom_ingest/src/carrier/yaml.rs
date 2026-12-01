use std::collections::BTreeMap;

use saphyr_parser::{Event, Parser, StrInput};

use super::{
    anchors::Anchors,
    header::Value,
    input,
    scalar::{self, Issue, Scalar},
};

const MAX_EVENTS: usize = 100_000;
const MAX_DEPTH: usize = 64;

struct Events<'a> {
    parser: Parser<'a, StrInput<'a>>,
    count: usize,
    anchors: Anchors<'a>,
}

impl<'a> Events<'a> {
    fn next(&mut self) -> Result<Event<'a>, Issue> {
        let (event, span) = self
            .parser
            .next()
            .ok_or("CARRIER_INVALID")?
            .map_err(|error| {
                if error.info() == "while parsing node, found unknown anchor" {
                    "YAML_ALIAS"
                } else {
                    "CARRIER_INVALID"
                }
            })?;
        self.count += 1;
        if matches!(event, Event::Alias(_)) {
            return Err("YAML_ALIAS");
        }
        if self.count > MAX_EVENTS {
            return Err("YAML_LIMIT");
        }
        match event {
            Event::Scalar(_, _, id, _)
            | Event::MappingStart(id, _)
            | Event::SequenceStart(id, _)
                if id != 0 =>
            {
                self.anchors.insert(span.start.index())?;
            }
            _ => {}
        }
        Ok(event)
    }
}

fn value<'a>(
    event: Event<'a>,
    events: &mut Events<'a>,
    depth: usize,
) -> Result<Value, Issue> {
    match event {
        Event::Scalar(text, style, _, tag) => Ok(Value::Scalar(
            scalar::resolve(&text, style, tag.as_deref())?,
        )),
        Event::MappingStart(_, tag) if depth < MAX_DEPTH => {
            let kind = scalar::explicit_tag(tag.as_deref())?;
            if !matches!(kind, None | Some("map" | "set")) {
                return Err("CARRIER_INVALID");
            }
            let mut values = BTreeMap::new();
            loop {
                let key = match events.next()? {
                    Event::MappingEnd if kind == Some("set") => {
                        return Ok(Value::Set(values.into_keys().collect()));
                    }
                    Event::MappingEnd => return Ok(Value::Mapping(values)),
                    Event::Scalar(text, style, _, tag) => {
                        let Scalar::Text(key) =
                            scalar::resolve(&text, style, tag.as_deref())?
                        else {
                            return Err("YAML_MAPPING_KEY");
                        };
                        key
                    }
                    _ => return Err("YAML_MAPPING_KEY"),
                };
                if values.contains_key(&key) {
                    return Err("YAML_DUPLICATE_KEY");
                }
                let child = events.next()?;
                values.insert(key, value(child, events, depth + 1)?);
            }
        }
        Event::SequenceStart(_, tag) if depth < MAX_DEPTH => {
            let kind = scalar::explicit_tag(tag.as_deref())?;
            if !matches!(kind, None | Some("seq" | "omap" | "pairs")) {
                return Err("CARRIER_INVALID");
            }
            let pairs = matches!(kind, Some("omap" | "pairs"));
            let mut entries = Vec::new();
            let mut pair_entries = Vec::new();
            loop {
                let child = events.next()?;
                if matches!(child, Event::SequenceEnd) {
                    return Ok(if pairs && !pair_entries.is_empty() {
                        Value::Pairs(pair_entries)
                    } else {
                        Value::Sequence(entries)
                    });
                }
                if pairs {
                    if depth + 1 >= MAX_DEPTH {
                        return Err("YAML_LIMIT");
                    }
                    if !matches!(child, Event::MappingStart(..)) {
                        return Err("CARRIER_INVALID");
                    }
                    let key = events.next()?;
                    if matches!(key, Event::MappingEnd) {
                        return Err("CARRIER_INVALID");
                    }
                    let key = value(key, events, depth + 2)?;
                    let item = events.next()?;
                    let item = value(item, events, depth + 2)?;
                    if !matches!(events.next()?, Event::MappingEnd) {
                        return Err("CARRIER_INVALID");
                    }
                    pair_entries.push((key, item));
                } else {
                    entries.push(value(child, events, depth + 1)?);
                }
            }
        }
        Event::MappingStart(..) | Event::SequenceStart(..) => {
            Err("YAML_LIMIT")
        }
        _ => Err("YAML_INVALID"),
    }
}

pub(super) fn parse(header: &str) -> Result<Value, Issue> {
    let header = input::prepare(header)?;
    let mut events = Events {
        parser: Parser::new_from_str(&header),
        count: 0,
        anchors: Anchors::new(&header),
    };
    if !matches!(events.next()?, Event::StreamStart)
        || !matches!(events.next()?, Event::DocumentStart(_))
    {
        return Err("CARRIER_INVALID");
    }
    let first = events.next()?;
    let parsed = value(first, &mut events, 0)?;
    if !matches!(events.next()?, Event::DocumentEnd)
        || !matches!(events.next()?, Event::StreamEnd)
    {
        return Err("CARRIER_INVALID");
    }
    if !matches!(parsed, Value::Mapping(_)) {
        return Err("YAML_NOT_MAPPING");
    }
    Ok(parsed)
}
