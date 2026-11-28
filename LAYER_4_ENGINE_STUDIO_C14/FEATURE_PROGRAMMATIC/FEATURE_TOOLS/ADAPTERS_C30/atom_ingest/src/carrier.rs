use std::{borrow::Cow, collections::BTreeMap, str};

use saphyr_parser::{Event, Parser, StrInput};
use sha2::{Digest, Sha256};

const MAX_EVENTS: usize = 100_000;
const MAX_DEPTH: usize = 64;

#[derive(Default)]
pub struct Carrier<'a> {
    pub atom_id: Option<String>,
    pub status: Option<String>,
    pub version: Option<i64>,
    pub header: Option<Cow<'a, str>>,
    pub body: Option<Cow<'a, str>>,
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
        Event::Scalar(text, _, _, _) => Ok(Value::Scalar(text.into_owned())),
        Event::MappingStart(..) if depth < MAX_DEPTH => {
            let mut values = BTreeMap::new();
            loop {
                let key = match next(parser, count)? {
                    Event::MappingEnd => return Ok(Value::Mapping(values)),
                    Event::Scalar(text, style, _, _) => {
                        if text == "<<"
                            && style == saphyr_parser::ScalarStyle::Plain
                        {
                            return Err("YAML_UNSUPPORTED");
                        }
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
        Event::SequenceStart(..) if depth < MAX_DEPTH => loop {
            let child = next(parser, count)?;
            if matches!(child, Event::SequenceEnd) {
                return Ok(Value::Other);
            }
            value(child, parser, count, depth + 1)?;
        },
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

fn split(text: &str) -> Result<(&str, &str), Issue> {
    let (start, remaining) = text.split_once('\n').ok_or("CARRIER_INVALID")?;
    let (end, issue) = match start {
        "---" => ("\n---\n", None),
        "+++" => ("\n+++\n", Some("CARRIER_UNSUPPORTED")),
        _ => return Err("CARRIER_INVALID"),
    };
    let parts = remaining.split_once(end).ok_or("CARRIER_INVALID")?;
    issue.map_or(Ok(parts), Err)
}

pub fn parse(raw: &[u8]) -> Carrier<'_> {
    let mut row = Carrier {
        sha256: Some(format!("{:x}", Sha256::digest(raw))),
        ..Carrier::default()
    };
    let parsed = (|| -> Result<(), Issue> {
        let text = str::from_utf8(raw).map_err(|_| "CARRIER_INVALID")?;
        let normalized = if text.contains("\r\n") {
            Cow::Owned(text.replace("\r\n", "\n"))
        } else {
            Cow::Borrowed(text)
        };
        let (header, body) = split(&normalized)?;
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
        match normalized {
            Cow::Borrowed(text) => {
                let (header, body) = split(text)?;
                row.header = Some(Cow::Borrowed(header));
                row.body = Some(Cow::Borrowed(body));
            }
            Cow::Owned(_) => {
                row.header = Some(Cow::Owned(header.to_owned()));
                row.body = Some(Cow::Owned(body.to_owned()));
            }
        }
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
        assert_eq!(row.body.as_deref(), Some("Body\n"));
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
}
