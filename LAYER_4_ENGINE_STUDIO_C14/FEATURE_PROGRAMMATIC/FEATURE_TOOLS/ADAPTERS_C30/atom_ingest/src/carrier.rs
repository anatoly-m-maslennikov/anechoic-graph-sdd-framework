use std::{collections::BTreeMap, str};

use saphyr_parser::{Event, Parser, StrInput};
use sha2::{Digest, Sha256};

use crate::{
    framing,
    yaml_scalar::{self, Issue, Scalar},
};

const MAX_EVENTS: usize = 100_000;
const MAX_DEPTH: usize = 64;

#[derive(Default)]
pub struct Carrier<'a> {
    pub atom_id: Option<String>,
    pub status: Option<String>,
    pub version: Option<i64>,
    pub header: Option<&'a str>,
    pub body: Option<&'a str>,
    pub sha256: Option<String>,
    pub issue: Option<&'static str>,
}

#[derive(PartialEq)]
enum Value {
    Scalar(Scalar),
    Mapping(BTreeMap<String, Value>),
    Other,
}

impl Value {
    pub fn get(&self, key: &str) -> Option<&Self> {
        match self {
            Self::Mapping(values) => values.get(key),
            _ => None,
        }
    }

    pub fn text(&self) -> Option<&str> {
        match self {
            Self::Scalar(Scalar::Text(value)) => Some(value),
            _ => None,
        }
    }

    pub fn integer(&self) -> Option<i64> {
        match self {
            Self::Scalar(Scalar::Integer(value)) => Some(*value),
            _ => None,
        }
    }

    pub fn mapping(&self) -> Option<&BTreeMap<String, Value>> {
        match self {
            Self::Mapping(values) => Some(values),
            _ => None,
        }
    }

    pub fn grouped(
        &self,
        group: &str,
        key: &str,
    ) -> Result<Option<&Self>, Issue> {
        alias([self.get(group).and_then(|v| v.get(key)), self.get(key)])
    }

    fn identity(&self) -> Result<Option<&str>, Issue> {
        let identity = self.get("identity");
        Ok(alias([
            identity.and_then(|v| v.get("id")),
            identity.and_then(|v| v.get("atom_id")),
            self.get("atom_id"),
        ])?
        .and_then(Self::text))
    }
}

fn alias<'a>(
    values: impl IntoIterator<Item = Option<&'a Value>>,
) -> Result<Option<&'a Value>, Issue> {
    let mut values = values.into_iter().flatten();
    let first = values.next();
    if values.any(|value| Some(value) != first) {
        return Err("CARRIER_ALIAS_CONFLICT");
    }
    Ok(first)
}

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
                        return Ok(Value::Other);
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
            loop {
                let child = next(parser, count)?;
                if matches!(child, Event::SequenceEnd) {
                    return Ok(Value::Other);
                }
                if pairs {
                    if depth + 1 >= MAX_DEPTH {
                        return Err("YAML_UNSUPPORTED");
                    }
                    if !matches!(child, Event::MappingStart(..)) {
                        return Err("CARRIER_INVALID");
                    }
                    for _ in 0..2 {
                        let item = next(parser, count)?;
                        if matches!(item, Event::MappingEnd) {
                            return Err("CARRIER_INVALID");
                        }
                        value(item, parser, count, depth + 2)?;
                    }
                    if !matches!(next(parser, count)?, Event::MappingEnd) {
                        return Err("CARRIER_INVALID");
                    }
                } else {
                    value(child, parser, count, depth + 1)?;
                }
            }
        }
        Event::MappingStart(..) | Event::SequenceStart(..) => {
            Err("YAML_UNSUPPORTED")
        }
        _ => Err("YAML_INVALID"),
    }
}

fn yaml(header: &str) -> Result<Value, Issue> {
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

fn read(raw: &[u8]) -> Result<(&str, &str, Value), Issue> {
    let text = str::from_utf8(raw).map_err(|_| "CARRIER_INVALID")?;
    let Some((start, end, body_start)) = framing::bounds(raw, b'-') else {
        return Err(
            if raw.starts_with(b"+++") && framing::bounds(raw, b'+').is_some()
            {
                "CARRIER_UNSUPPORTED"
            } else {
                "CARRIER_INVALID"
            },
        );
    };
    let header = &text[start..end.max(start)];
    Ok((header, &text[body_start..], yaml(header)?))
}

pub fn parse(raw: &[u8]) -> Carrier<'_> {
    let mut row = Carrier {
        sha256: Some(format!("{:x}", Sha256::digest(raw))),
        ..Carrier::default()
    };
    let parsed = (|| -> Result<(), Issue> {
        let (header, body, metadata) = read(raw)?;
        let atom_id = metadata.identity()?;
        let status =
            metadata.grouped("state", "status")?.and_then(Value::text);
        row.version = metadata
            .grouped("state", "version")?
            .and_then(Value::integer);
        row.atom_id = atom_id.map(str::to_owned);
        row.status = status.map(str::to_owned);
        row.header = Some(header);
        row.body = Some(body);
        Ok(())
    })();
    row.issue = parsed.err();
    row
}

pub fn manifest(raw: &[u8]) -> Result<(&str, String), Issue> {
    let (_, body, metadata) = read(raw)?;
    let required = "invalid Active Tier -1 Project Manifest header";
    let context = metadata.get("context").ok_or(required)?;
    let state = metadata.get("state").ok_or(required)?;
    if context.get("template").and_then(Value::text)
        != Some("project_manifest")
        || state.get("status").and_then(Value::text) != Some("active")
        || metadata.grouped("state", "status")?.and_then(Value::text)
            != Some("active")
        || metadata
            .grouped("state", "version")?
            .and_then(Value::integer)
            .is_none_or(|version| version < 1)
        || metadata
            .grouped("context", "tier")?
            .and_then(Value::integer)
            != Some(-1)
    {
        return Err(required);
    }
    let container = metadata
        .grouped("context", "container")?
        .and_then(Value::mapping)
        .ok_or(required)?;
    if container.len() != 1
        || container
            .get("component")
            .and_then(Value::text)
            .is_none_or(|component| component.trim().is_empty())
    {
        return Err(required);
    }
    let id = metadata.identity()?.ok_or(required)?;
    Ok((body, id.to_owned()))
}

#[cfg(test)]
mod tests {
    use super::parse;

    #[test]
    fn extracts_native_fields_and_preserves_body() {
        let row = parse(
            b"---\r\natom_id: AN-T-1\r\n\
              state: {status: active, version: 1}\r\n---\r\nBody\r\n",
        );
        assert_eq!(row.atom_id.as_deref(), Some("AN-T-1"));
        assert_eq!(row.status.as_deref(), Some("active"));
        assert_eq!(row.version, Some(1));
        assert_eq!(row.body, Some("Body\r\n"));
        assert_eq!(row.issue, None);
    }

    #[test]
    fn catches_duplicate_keys_and_aliases() {
        let duplicate = parse(b"---\na: {x: 1, x: 2}\n---\nBody");
        assert_eq!(duplicate.issue, Some("YAML_DUPLICATE_KEY"));
        let alias = parse(b"---\na: &x 1\nb: *x\n---\nBody");
        assert_eq!(alias.issue, Some("YAML_UNSUPPORTED"));
        let undefined = parse(b"---\na: *x\n---\nBody");
        assert_eq!(undefined.issue, Some("YAML_UNSUPPORTED"));
    }

    #[test]
    fn matches_python_key_and_tag_checks() {
        for key in ["1", "ON", "0x10", "1.2", "null", "2026-11-28"] {
            let raw = format!("---\na: {{{key}: bad}}\n---\n");
            assert_eq!(parse(raw.as_bytes()).issue, Some("YAML_INVALID"));
        }
        assert_eq!(parse(b"---\n'1': good\n---\n").issue, None);
        assert_eq!(parse(b"---\n!!str 1: good\n---\n").issue, None);
        for raw in [
            b"---\natom_id: !unknown X\n---\n".as_slice(),
            b"---\na: !unknown {b: c}\n---\n",
            b"---\na: !unknown [b]\n---\n",
        ] {
            assert_eq!(parse(raw).issue, Some("CARRIER_INVALID"));
        }
    }

    #[test]
    fn resolves_yaml_values_and_identity_aliases() {
        for (spelling, expected) in [
            ("010", Some(8)),
            ("0x10", Some(16)),
            ("1_000", Some(1000)),
            ("1:10", Some(70)),
            ("'7'", None),
            ("!!str 7", None),
        ] {
            let raw = format!(
                "---\nidentity: {{id: AN-T-1}}\nstate: {{version: {spelling}}}\n---\n"
            );
            let row = parse(raw.as_bytes());
            assert_eq!(row.issue, None, "{spelling}");
            assert_eq!(row.atom_id.as_deref(), Some("AN-T-1"));
            assert_eq!(row.version, expected, "{spelling}");
        }
        let conflict =
            parse(b"---\natom_id: AN-T-1\nidentity: {id: AN-T-2}\n---\n");
        assert_eq!(conflict.issue, Some("CARRIER_ALIAS_CONFLICT"));
        for text in [
            "a: !!int nope",
            "a: !!omap [bad]",
            "a: !!pairs [{a: 1, b: 2}]",
            "a: 2026-02-31",
            "a: !!binary A",
        ] {
            let raw = format!("---\n{text}\n---\n");
            assert_eq!(
                parse(raw.as_bytes()).issue,
                Some("CARRIER_INVALID"),
                "{text}"
            );
        }
        assert_eq!(
            parse(b"---\n!!set {a: null}\n---\n").issue,
            Some("YAML_INVALID")
        );
        assert_eq!(
            parse(b"---\natom_id: ! AN-T-1\na: !!omap [{1: a}]\n---\n").issue,
            None
        );
    }
}
