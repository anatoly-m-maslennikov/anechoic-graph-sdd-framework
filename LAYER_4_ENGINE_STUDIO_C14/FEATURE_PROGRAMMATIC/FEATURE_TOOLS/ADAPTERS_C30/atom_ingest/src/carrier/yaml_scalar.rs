use std::{num::IntErrorKind, sync::LazyLock};

use regex::RegexSet;
use saphyr_parser::{ScalarStyle, Tag};

use super::scalar_formats::{DATE, TIMESTAMP, valid_binary, valid_timestamp};

pub(super) type Issue = &'static str;

#[derive(PartialEq)]
pub(super) enum Scalar {
    Text(String),
    Integer(i64),
    Other,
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
        "null" => Ok(Scalar::Other),
        "bool"
            if matches!(
                text.to_ascii_lowercase().as_str(),
                "yes" | "no" | "true" | "false" | "on" | "off"
            ) =>
        {
            Ok(Scalar::Other)
        }
        "float" if valid_float(text) => Ok(Scalar::Other),
        "timestamp" if valid_timestamp(text) => Ok(Scalar::Other),
        "binary" if valid_binary(text) => Ok(Scalar::Other),
        "merge" => Err("YAML_UNSUPPORTED"),
        _ => Err(invalid),
    }
}

fn integer(text: &str) -> Option<Scalar> {
    let text = text.replace('_', "");
    let negative = text.starts_with('-');
    let digits = text.strip_prefix(['-', '+']).unwrap_or(&text);
    let number = if let Some(digits) = digits.strip_prefix("0b") {
        radix(digits, 2, negative)?
    } else if let Some(digits) = digits.strip_prefix("0x") {
        radix(digits, 16, negative)?
    } else if digits.starts_with('0') {
        radix(digits, 8, negative)?
    } else {
        let mut total = Some(0i64);
        for part in digits.split(':') {
            let part = radix(part, 10, negative)?;
            total = total.zip(part).and_then(|(total, part)| {
                total.checked_mul(60)?.checked_add(part)
            });
        }
        total
    };
    Some(number.map_or(Scalar::Other, Scalar::Integer))
}

fn radix(digits: &str, radix: u32, negative: bool) -> Option<Option<i64>> {
    if digits.is_empty() || !digits.chars().all(|digit| digit.is_digit(radix))
    {
        return None;
    }
    let number = if negative {
        i64::from_str_radix(&format!("-{digits}"), radix)
    } else {
        i64::from_str_radix(digits, radix)
    };
    match number {
        Ok(value) => Some(Some(value)),
        Err(error)
            if matches!(
                error.kind(),
                IntErrorKind::PosOverflow | IntErrorKind::NegOverflow
            ) =>
        {
            Some(None)
        }
        Err(_) => None,
    }
}

fn valid_float(text: &str) -> bool {
    let text = text.replace('_', "").to_ascii_lowercase();
    let text = text.strip_prefix(['-', '+']).unwrap_or(&text);
    matches!(text, ".inf" | ".nan")
        || text.split(':').all(|part| part.parse::<f64>().is_ok())
}
