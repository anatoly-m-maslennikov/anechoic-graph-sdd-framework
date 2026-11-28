use std::{borrow::Cow, sync::LazyLock};

use num_bigint::BigInt;

use regex::RegexSet;
use saphyr_parser::{ScalarStyle, Tag};

use super::scalar_formats::{DATE, TIMESTAMP, Timestamp, binary, timestamp};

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
        "merge" => Err("YAML_UNSUPPORTED"),
        _ => Err(invalid),
    }
}

fn integer(text: &str) -> Option<Scalar> {
    let text = normalized_number(text);
    let negative = text.starts_with('-');
    let digits = text.strip_prefix(['-', '+']).unwrap_or(&text);
    let (digits, base) = if let Some(digits) = digits.strip_prefix("0b") {
        (digits, 2)
    } else if let Some(digits) = digits.strip_prefix("0x") {
        (digits, 16)
    } else if digits.starts_with('0') {
        (digits, 8)
    } else {
        (digits, 10)
    };
    if !digits.contains(':') {
        let signed = if negative {
            Cow::Owned(format!("-{digits}"))
        } else {
            Cow::Borrowed(digits)
        };
        if let Ok(number) = i64::from_str_radix(&signed, base) {
            return Some(Scalar::Integer(number));
        }
    }
    let number = if base == 10 && digits.contains(':') {
        digits.split(':').try_fold(BigInt::from(0), |acc, part| {
            BigInt::parse_bytes(part.as_bytes(), 10)
                .map(|value| acc * 60 + value)
        })?
    } else {
        BigInt::parse_bytes(digits.as_bytes(), base)?
    };
    let number = if negative { -number } else { number };
    Some(
        i64::try_from(&number)
            .map_or(Scalar::LargeInteger(number), Scalar::Integer),
    )
}

fn normalized_number(text: &str) -> Cow<'_, str> {
    if text.contains('_') {
        Cow::Owned(text.replace('_', ""))
    } else {
        Cow::Borrowed(text)
    }
}

fn float(text: &str) -> Option<f64> {
    let text = normalized_number(text).to_ascii_lowercase();
    let digits = text.strip_prefix(['-', '+']).unwrap_or(&text);
    let value = match digits {
        ".inf" => f64::INFINITY,
        ".nan" => f64::NAN,
        digits if digits.contains(':') => {
            digits.split(':').try_fold(0.0, |acc, part| {
                part.parse::<f64>().ok().map(|value| acc * 60.0 + value)
            })?
        }
        digits => digits.parse().ok()?,
    };
    Some(if text.starts_with('-') { -value } else { value })
}
