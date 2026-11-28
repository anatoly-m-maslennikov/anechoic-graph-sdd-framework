use std::{collections::BTreeMap, str, sync::LazyLock};

use regex::RegexSet;
use saphyr_parser::{Event, Parser, ScalarStyle, StrInput, Tag};
use sha2::{Digest, Sha256};

use crate::framing;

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

enum Value {
    Scalar(String),
    Mapping(BTreeMap<String, Value>),
    Other,
}

impl Value {
    fn get(&self, key: &str) -> Option<&Self> {
        match self {
            Self::Mapping(values) => values.get(key),
            _ => None,
        }
    }

    fn scalar(&self) -> Option<&str> {
        match self {
            Self::Scalar(value) => Some(value),
            _ => None,
        }
    }
}

type Issue = &'static str;

const SCALAR_TAGS: &[&str] =
    &["str", "int", "float", "bool", "null", "timestamp", "binary"];

// The Python SafeLoader resolves these plain scalars to non-string values.
static TYPED_KEYS: LazyLock<Result<RegexSet, regex::Error>> =
    LazyLock::new(|| {
        RegexSet::new([
            concat!(
                r"\A(?:yes|Yes|YES|no|No|NO|true|True|TRUE|false|False|FALSE",
                r"|on|On|ON|off|Off|OFF)\z",
            ),
            concat!(
                r"\A[-+]?(?:[0-9][0-9_]*\.[0-9_]*(?:[eE][-+][0-9]+)?",
                r"|[0-9][0-9_]*(?::[0-5]?[0-9])+\.[0-9_]*",
                r"|\.(?:inf|Inf|INF))\z",
            ),
            r"\A\.(?:[0-9][0-9_]*(?:[eE][-+][0-9]+)?|nan|NaN|NAN)\z",
            concat!(
                r"\A[-+]?(?:0b[01_]+|0[0-7_]+|0|[1-9][0-9_]*(?::[0-5]?[0-9])*",
                r"|0x[0-9a-fA-F_]+)\z",
            ),
            r"\A(?:~|null|Null|NULL|)\z",
            concat!(
                r"\A[0-9]{4}-(?:[0-9]{2}-[0-9]{2}|[0-9]{1,2}-[0-9]{1,2}",
                r"(?:[Tt]|[ \t]+)[0-9]{1,2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]*)?",
                r"(?:[ \t]*(?:Z|[-+][0-9]{1,2}(?::[0-9]{2})?))?)\z",
            ),
        ])
    });

fn key_type(
    text: &str,
    style: ScalarStyle,
    tag: Option<&Tag>,
) -> Result<(), Issue> {
    if tag.is_some_and(|tag| tag.is_yaml_core_schema() && tag.suffix == "str")
    {
        return Ok(());
    }
    if style == ScalarStyle::Plain && text == "<<" && tag.is_none()
        || tag.is_some_and(|tag| {
            tag.is_yaml_core_schema() && tag.suffix == "merge"
        })
    {
        return Err("YAML_UNSUPPORTED");
    }
    validate_tag(tag, SCALAR_TAGS)?;
    if tag.is_some()
        || style == ScalarStyle::Plain
            && text.as_bytes().first().is_none_or(|first| {
                b"yYnNtTfFoO-+0123456789.~".contains(first)
            })
            && TYPED_KEYS
                .as_ref()
                .map_err(|_| "YAML_INVALID")?
                .is_match(text)
    {
        return Err("YAML_INVALID");
    }
    if style == ScalarStyle::Plain && text == "=" {
        return Err("CARRIER_INVALID");
    }
    Ok(())
}

fn validate_tag(tag: Option<&Tag>, allowed: &[&str]) -> Result<(), Issue> {
    if tag.is_some_and(|tag| {
        !tag.is_yaml_core_schema() || !allowed.contains(&tag.suffix.as_str())
    }) {
        return Err("CARRIER_INVALID");
    }
    Ok(())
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
        Event::Scalar(text, _, _, tag) => {
            validate_tag(tag.as_deref(), SCALAR_TAGS)?;
            Ok(Value::Scalar(text.into_owned()))
        }
        Event::MappingStart(_, tag) if depth < MAX_DEPTH => {
            validate_tag(tag.as_deref(), &["map", "set"])?;
            let mut values = BTreeMap::new();
            loop {
                let key = match next(parser, count)? {
                    Event::MappingEnd => return Ok(Value::Mapping(values)),
                    Event::Scalar(text, style, _, tag) => {
                        key_type(&text, style, tag.as_deref())?;
                        text.into_owned()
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
            validate_tag(tag.as_deref(), &["seq", "omap", "pairs"])?;
            loop {
                let child = next(parser, count)?;
                if matches!(child, Event::SequenceEnd) {
                    return Ok(Value::Other);
                }
                value(child, parser, count, depth + 1)?;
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

pub fn parse(raw: &[u8]) -> Carrier<'_> {
    let mut row = Carrier {
        sha256: Some(format!("{:x}", Sha256::digest(raw))),
        ..Carrier::default()
    };
    let parsed = (|| -> Result<(), Issue> {
        let text = str::from_utf8(raw).map_err(|_| "CARRIER_INVALID")?;
        let Some((start, end, body_start)) = framing::bounds(raw, b'-') else {
            return Err(
                if raw.starts_with(b"+++")
                    && framing::bounds(raw, b'+').is_some()
                {
                    "CARRIER_UNSUPPORTED"
                } else {
                    "CARRIER_INVALID"
                },
            );
        };
        let header = &text[start..end.max(start)];
        let body = &text[body_start..];
        let metadata = yaml(header)?;
        let read = |name| {
            metadata
                .get(name)
                .or_else(|| metadata.get("state").and_then(|v| v.get(name)))
                .and_then(Value::scalar)
        };
        row.atom_id = metadata
            .get("atom_id")
            .or_else(|| {
                metadata.get("identity").and_then(|v| v.get("atom_id"))
            })
            .and_then(Value::scalar)
            .map(str::to_owned);
        row.status = read("status").map(str::to_owned);
        row.version = read("version").and_then(|version| version.parse().ok());
        row.header = Some(header);
        row.body = Some(body);
        Ok(())
    })();
    row.issue = parsed.err();
    row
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
}
