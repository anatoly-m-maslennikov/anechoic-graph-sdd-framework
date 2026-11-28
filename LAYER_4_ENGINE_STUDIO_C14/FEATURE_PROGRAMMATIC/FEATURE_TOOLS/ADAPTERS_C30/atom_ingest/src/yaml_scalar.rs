use std::{num::IntErrorKind, sync::LazyLock};

use chrono::NaiveDate;
use regex::{Regex, RegexSet};
use saphyr_parser::{ScalarStyle, Tag};

pub type Issue = &'static str;

#[derive(PartialEq)]
pub enum Scalar {
    Text(String),
    Integer(i64),
    Other,
}

const DATE: &str = r"[0-9]{4}-[0-9]{2}-[0-9]{2}";
const TIMESTAMP: &str = concat!(
    r"([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})",
    r"(?:[Tt]|[ \t]+)([0-9]{1,2}):([0-9]{2}):([0-9]{2})",
    r"(?:\.[0-9]*)?(?:[ \t]*(?:Z|[-+]([0-9]{1,2})(?::([0-9]{2}))?))?",
);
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
static TIMESTAMP_PARTS: LazyLock<Result<Regex, regex::Error>> =
    LazyLock::new(|| Regex::new(&format!(r"\A{TIMESTAMP}\z")));

pub fn explicit_tag(tag: Option<&Tag>) -> Result<Option<&str>, Issue> {
    match tag {
        None => Ok(None),
        Some(tag) if tag.handle.is_empty() && tag.suffix == "!" => Ok(None),
        Some(tag) if tag.is_yaml_core_schema() => Ok(Some(&tag.suffix)),
        _ => Err("CARRIER_INVALID"),
    }
}

pub fn resolve(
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

fn valid_timestamp(text: &str) -> bool {
    if NaiveDate::parse_from_str(text, "%Y-%m-%d").is_ok() {
        return text.len() == 10 && !text.starts_with("0000-");
    }
    let Some(parts) = TIMESTAMP_PARTS
        .as_ref()
        .ok()
        .and_then(|regex| regex.captures(text))
    else {
        return false;
    };
    let read = |index| {
        parts
            .get(index)
            .and_then(|part| part.as_str().parse::<u32>().ok())
    };
    let (Some(year), Some(month), Some(day)) = (read(1), read(2), read(3))
    else {
        return false;
    };
    year > 0
        && NaiveDate::from_ymd_opt(year as i32, month, day)
            .and_then(|date| date.and_hms_opt(read(4)?, read(5)?, read(6)?))
            .is_some()
        && read(7).unwrap_or(0) * 60 + read(8).unwrap_or(0) < 24 * 60
}

fn valid_binary(text: &str) -> bool {
    if !text.is_ascii() {
        return false;
    }
    let mut digits = 0;
    let mut padding = 0;
    for byte in text.bytes() {
        match byte {
            b'A'..=b'Z' | b'a'..=b'z' | b'0'..=b'9' | b'+' | b'/' => {
                digits += 1;
                padding = 0;
            }
            b'=' => padding += 1,
            _ => {}
        }
    }
    match digits % 4 {
        0 => true,
        2 => padding >= 2,
        3 => padding >= 1,
        _ => false,
    }
}
