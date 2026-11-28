use std::collections::BTreeMap;

use saphyr_parser::{Event, Parser, StrInput};

use super::{
    header::Value,
    yaml_scalar::{self, Issue, Scalar},
};

const MAX_EVENTS: usize = 100_000;
const MAX_DEPTH: usize = 64;

fn next<'a>(
    parser: &mut Parser<'a, StrInput<'a>>,
    count: &mut usize,
) -> Result<Event<'a>, Issue> {
    let (event, _) =
        parser.next().ok_or("CARRIER_INVALID")?.map_err(|error| {
            if error.info() == "while parsing node, found unknown anchor" {
                "YAML_UNSUPPORTED"
            } else {
                "CARRIER_INVALID"
            }
        })?;
    *count += 1;
    if matches!(event, Event::Alias(_)) || *count > MAX_EVENTS {
        return Err("YAML_UNSUPPORTED");
    }
    Ok(event)
}

fn value<'a>(
    event: Event<'a>,
    parser: &mut Parser<'a, StrInput<'a>>,
    count: &mut usize,
    depth: usize,
) -> Result<Value, Issue> {
    match event {
        Event::Scalar(text, style, _, tag) => Ok(Value::Scalar(
            yaml_scalar::resolve(&text, style, tag.as_deref())?,
        )),
        Event::MappingStart(_, tag) if depth < MAX_DEPTH => {
            let kind = yaml_scalar::explicit_tag(tag.as_deref())?;
            if !matches!(kind, None | Some("map" | "set")) {
                return Err("CARRIER_INVALID");
            }
            let mut values = BTreeMap::new();
            loop {
                let key = match next(parser, count)? {
                    Event::MappingEnd if kind == Some("set") => {
                        return Ok(Value::Set(values.into_keys().collect()));
                    }
                    Event::MappingEnd => return Ok(Value::Mapping(values)),
                    Event::Scalar(text, style, _, tag) => {
                        let Scalar::Text(key) = yaml_scalar::resolve(
                            &text,
                            style,
                            tag.as_deref(),
                        )?
                        else {
                            return Err("YAML_INVALID");
                        };
                        key
                    }
                    _ => return Err("YAML_INVALID"),
                };
                if values.contains_key(&key) {
                    return Err("YAML_DUPLICATE_KEY");
                }
                let child = next(parser, count)?;
                values.insert(key, value(child, parser, count, depth + 1)?);
            }
        }
        Event::SequenceStart(_, tag) if depth < MAX_DEPTH => {
            let kind = yaml_scalar::explicit_tag(tag.as_deref())?;
            if !matches!(kind, None | Some("seq" | "omap" | "pairs")) {
                return Err("CARRIER_INVALID");
            }
            let pairs = matches!(kind, Some("omap" | "pairs"));
            let mut entries = Vec::new();
            let mut pair_entries = Vec::new();
            loop {
                let child = next(parser, count)?;
                if matches!(child, Event::SequenceEnd) {
                    return Ok(if pairs {
                        Value::Pairs(pair_entries)
                    } else {
                        Value::Sequence(entries)
                    });
                }
                if pairs {
                    if depth + 1 >= MAX_DEPTH {
                        return Err("YAML_UNSUPPORTED");
                    }
                    if !matches!(child, Event::MappingStart(..)) {
                        return Err("CARRIER_INVALID");
                    }
                    let key = next(parser, count)?;
                    if matches!(key, Event::MappingEnd) {
                        return Err("CARRIER_INVALID");
                    }
                    let key = value(key, parser, count, depth + 2)?;
                    let item = next(parser, count)?;
                    let item = value(item, parser, count, depth + 2)?;
                    if !matches!(next(parser, count)?, Event::MappingEnd) {
                        return Err("CARRIER_INVALID");
                    }
                    pair_entries.push((key, item));
                } else {
                    entries.push(value(child, parser, count, depth + 1)?);
                }
            }
        }
        Event::MappingStart(..) | Event::SequenceStart(..) => {
            Err("YAML_UNSUPPORTED")
        }
        _ => Err("YAML_INVALID"),
    }
}

pub(super) fn parse(header: &str) -> Result<Value, Issue> {
    let mut parser = Parser::new_from_str(header);
    let mut count = 0;
    if !matches!(next(&mut parser, &mut count)?, Event::StreamStart)
        || !matches!(next(&mut parser, &mut count)?, Event::DocumentStart(_))
    {
        return Err("YAML_INVALID");
    }
    let first = next(&mut parser, &mut count)?;
    let parsed = value(first, &mut parser, &mut count, 0)?;
    if !matches!(parsed, Value::Mapping(_))
        || !matches!(next(&mut parser, &mut count)?, Event::DocumentEnd)
        || !matches!(next(&mut parser, &mut count)?, Event::StreamEnd)
    {
        return Err("YAML_INVALID");
    }
    Ok(parsed)
}
