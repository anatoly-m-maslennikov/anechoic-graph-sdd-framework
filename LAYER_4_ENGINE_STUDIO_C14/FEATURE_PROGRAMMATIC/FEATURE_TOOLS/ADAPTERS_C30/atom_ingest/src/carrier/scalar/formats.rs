use std::sync::LazyLock;

use base64::{
    Engine, alphabet,
    engine::{DecodePaddingMode, GeneralPurpose, GeneralPurposeConfig},
};
use chrono::{DateTime, FixedOffset, NaiveDate, NaiveDateTime, TimeZone};
use regex::Regex;

#[derive(PartialEq)]
pub(in crate::carrier) enum Timestamp {
    Date(NaiveDate),
    Local(NaiveDateTime),
    Offset(DateTime<FixedOffset>),
}

pub(super) const DATE: &str = r"[0-9]{4}-[0-9]{2}-[0-9]{2}";
pub(super) const TIMESTAMP: &str = concat!(
    r"([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})",
    r"(?:[Tt]|[ \t]+)([0-9]{1,2}):([0-9]{2}):([0-9]{2})",
    r"(?:\.([0-9]*))?(?:[ \t]*(Z|([-+])([0-9]{1,2})(?::([0-9]{2}))?))?",
);

static TIMESTAMP_PARTS: LazyLock<Result<Regex, regex::Error>> =
    LazyLock::new(|| Regex::new(&format!(r"\A{TIMESTAMP}\z")));

pub(super) fn timestamp(text: &str) -> Option<Timestamp> {
    if text.starts_with("0000-") {
        return None;
    }
    if let Some(date) = date_only(text) {
        return Some(Timestamp::Date(date));
    }
    let parts = TIMESTAMP_PARTS.as_ref().ok()?.captures(text)?;
    let field = |index| parts.get(index).map(|part| part.as_str());
    let digits = |index| field(index)?.parse::<u32>().ok();
    let nanos = field(7)
        .unwrap_or("")
        .bytes()
        .take(6)
        .enumerate()
        .map(|(i, byte)| u32::from(byte - b'0') * 10u32.pow(8 - i as u32))
        .sum();
    let local =
        NaiveDate::from_ymd_opt(digits(1)? as i32, digits(2)?, digits(3)?)?
            .and_hms_nano_opt(digits(4)?, digits(5)?, digits(6)?, nanos)?;
    if field(8).is_none() {
        return Some(Timestamp::Local(local));
    }
    let seconds =
        (digits(10).unwrap_or(0) * 60 + digits(11).unwrap_or(0)) * 60;
    let sign = if field(9) == Some("-") { -1 } else { 1 };
    FixedOffset::east_opt(sign * seconds as i32)?
        .from_local_datetime(&local)
        .single()
        .map(Timestamp::Offset)
}

fn date_only(text: &str) -> Option<NaiveDate> {
    let (year, rest) = text.split_once('-')?;
    let (month, day) = rest.split_once('-')?;
    if year.len() != 4
        || !(1..=2).contains(&month.len())
        || !(1..=2).contains(&day.len())
        || ![year, month, day]
            .iter()
            .all(|part| part.bytes().all(|byte| byte.is_ascii_digit()))
    {
        return None;
    }
    NaiveDate::parse_from_str(text, "%Y-%m-%d").ok()
}

const BASE64: GeneralPurpose = GeneralPurpose::new(
    &alphabet::STANDARD,
    GeneralPurposeConfig::new()
        .with_decode_padding_mode(DecodePaddingMode::RequireNone)
        .with_decode_allow_trailing_bits(true),
);

pub(super) fn binary(text: &str) -> Option<Vec<u8>> {
    if !text.is_ascii() {
        return None;
    }
    let mut digits = Vec::new();
    let mut padding = 0;
    for byte in text.bytes() {
        match byte {
            b'A'..=b'Z' | b'a'..=b'z' | b'0'..=b'9' | b'+' | b'/' => {
                digits.push(byte);
                padding = 0;
            }
            b'=' => padding += 1,
            _ => {}
        }
    }
    match digits.len() % 4 {
        0 => {}
        2 if padding >= 2 => {}
        3 if padding >= 1 => {}
        _ => return None,
    }
    BASE64.decode(digits).ok()
}
