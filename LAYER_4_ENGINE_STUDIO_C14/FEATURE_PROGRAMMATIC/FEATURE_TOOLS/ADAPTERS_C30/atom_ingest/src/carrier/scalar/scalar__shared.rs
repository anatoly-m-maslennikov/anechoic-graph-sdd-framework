#[path = "formats.rs"]
mod formats;
#[cfg(feature = "staging")]
mod iso_datetime;
#[path = "numbers.rs"]
mod numbers;

use std::sync::LazyLock;

use num_bigint::BigInt;

use regex::RegexSet;
use saphyr_parser::{ScalarStyle, Tag};

pub(super) use formats::Timestamp;
use formats::{DATE, TIMESTAMP, binary, timestamp};
#[cfg(feature = "staging")]
use iso_datetime::datetime_text;
use numbers::{float, integer};

pub(super) type Issue = &'static str;

#[derive(PartialEq)]
pub(super) enum Scalar {
    Text(String),
    Integer(i64),
    LargeInteger(BigInt),
    Null,
    Boolean(bool),
    Float(f64),
    Timestamp(Timestamp),
    Binary(Vec<u8>),
}

const IMPLICIT_TAGS: &[&str] = &[
    "bool",
    "float",
    "int",
    "null",
    "timestamp",
    "merge",
    "value",
];
// Match the YAML 1.1 resolver used by the Python carrier reader.
static RESOLVER: LazyLock<Result<RegexSet, regex::Error>> = LazyLock::new(
    || {
        RegexSet::new([
        r"\A(?:yes|Yes|YES|no|No|NO|true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF)\z".to_owned(),
        concat!(
            r"\A(?:[-+]?(?:[0-9][0-9_]*\.[0-9_]*(?:[eE][-+][0-9]+)?",
            r"|[0-9][0-9_]*(?::[0-5]?[0-9])+\.[0-9_]*|\.(?:inf|Inf|INF))",
            r"|\.(?:[0-9][0-9_]*(?:[eE][-+][0-9]+)?|nan|NaN|NAN))\z",
        ).to_owned(),
        r"\A[-+]?(?:0b[01_]+|0[0-7_]+|0|[1-9][0-9_]*(?::[0-5]?[0-9])*|0x[0-9a-fA-F_]+)\z".to_owned(),
        r"\A(?:~|null|Null|NULL|)\z".to_owned(),
        format!(r"\A(?:{DATE}|{TIMESTAMP})\z"),
        r"\A<<\z".to_owned(),
        r"\A=\z".to_owned(),
    ])
    },
);

pub(super) fn explicit_tag(tag: Option<&Tag>) -> Result<Option<&str>, Issue> {
    match tag {
        None => Ok(None),
        Some(tag) if tag.handle.is_empty() && tag.suffix == "!" => Ok(None),
        Some(tag) if tag.is_yaml_core_schema() => Ok(Some(&tag.suffix)),
        Some(tag) if tag.handle.is_empty() => tag
            .suffix
            .strip_prefix("tag:yaml.org,2002:")
            .map(Some)
            .ok_or("CARRIER_INVALID"),
        _ => Err("CARRIER_INVALID"),
    }
}

pub(super) fn resolve(
    text: &str,
    style: ScalarStyle,
    tag: Option<&Tag>,
) -> Result<Scalar, Issue> {
    let invalid = "CARRIER_INVALID";
    let kind = match explicit_tag(tag)? {
        Some(kind) => kind,
        None if style == ScalarStyle::Plain
            && text.as_bytes().first().is_none_or(|byte| {
                b"yYnNtTfFoO-+0123456789.~<=".contains(byte)
            }) =>
        {
            RESOLVER
                .as_ref()
                .map_err(|_| invalid)?
                .matches(text)
                .iter()
                .next()
                .map_or("str", |index| IMPLICIT_TAGS[index])
        }
        None => "str",
    };
    match kind {
        "str" => Ok(Scalar::Text(text.to_owned())),
        "int" => integer(text).ok_or(invalid),
        "null" => Ok(Scalar::Null),
        "bool" => match text.to_ascii_lowercase().as_str() {
            "yes" | "true" | "on" => Ok(Scalar::Boolean(true)),
            "no" | "false" | "off" => Ok(Scalar::Boolean(false)),
            _ => Err(invalid),
        },
        "float" => float(text).map(Scalar::Float).ok_or(invalid),
        "timestamp" => timestamp(text).map(Scalar::Timestamp).ok_or(invalid),
        "binary" => binary(text).map(Scalar::Binary).ok_or(invalid),
        "merge" => Err("YAML_MERGE"),
        _ => Err(invalid),
    }
}

#[cfg(feature = "staging")]
impl Scalar {
    pub(super) fn is_datetime(&self) -> bool {
        match self {
            Self::Timestamp(Timestamp::Local(_) | Timestamp::Offset(_)) => {
                true
            }
            Self::Text(text) => datetime_text(text),
            _ => false,
        }
    }
}
