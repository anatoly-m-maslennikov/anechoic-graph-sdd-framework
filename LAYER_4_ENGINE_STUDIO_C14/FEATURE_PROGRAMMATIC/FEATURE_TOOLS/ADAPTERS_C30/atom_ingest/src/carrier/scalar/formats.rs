use std::sync::LazyLock;

use base64::{
    Engine, alphabet,
    engine::{DecodePaddingMode, GeneralPurpose, GeneralPurposeConfig},
};
use chrono::{
    DateTime, Datelike, FixedOffset, NaiveDate, NaiveDateTime, TimeZone,
};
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
    if text.len() == 10
        && let Ok(date) = NaiveDate::parse_from_str(text, "%Y-%m-%d")
    {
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

pub(super) fn datetime_text(text: &str) -> bool {
    for (length, format, monday) in [
        (10, "%Y-%m-%d", ""),
        (8, "%Y%m%d", ""),
        (10, "%G-W%V-%u", ""),
        (8, "%GW%V%u", ""),
        (8, "%G-W%V-%u", "-1"),
        (7, "%GW%V%u", "1"),
    ] {
        let Some(date) = text.get(..length) else {
            continue;
        };
        let date = if monday.is_empty() {
            NaiveDate::parse_from_str(date, format)
        } else {
            NaiveDate::parse_from_str(&format!("{date}{monday}"), format)
        };
        if !date.is_ok_and(|date| (1..=9999).contains(&date.year())) {
            continue;
        }
        let mut time = text[length..].chars();
        if time.next().is_none() || iso_clock(time.as_str()) {
            return true;
        }
    }
    false
}

fn iso_clock(text: &str) -> bool {
    if let Some(clock) = text.strip_suffix('Z') {
        return time_seconds(clock, false).is_some();
    }
    if let Some(zone) = text.find(['+', '-']) {
        return time_seconds(&text[..zone], false).is_some()
            && time_seconds(&text[zone + 1..], true).is_some();
    }
    time_seconds(text, false).is_some()
}

fn time_seconds(text: &str, offset: bool) -> Option<u32> {
    let whole = if let Some((whole, fraction)) = text.split_once(['.', ',']) {
        if fraction.is_empty()
            || !fraction.bytes().all(|byte| byte.is_ascii_digit())
        {
            return None;
        }
        whole
    } else {
        text
    };
    let read = |text: &[u8]| {
        if let [a @ b'0'..=b'9', b @ b'0'..=b'9'] = *text {
            Some(u32::from(a - b'0') * 10 + u32::from(b - b'0'))
        } else {
            None
        }
    };
    let parts = whole.as_bytes();
    let hour = read(parts.get(..2)?)?;
    let (minute, second) = match &parts[2..] {
        [] => (0, 0),
        [a, b] | [b':', a, b] => (read(&[*a, *b])?, 0),
        [a, b, c, d] | [b':', a, b, b':', c, d] => {
            (read(&[*a, *b])?, read(&[*c, *d])?)
        }
        _ => return None,
    };
    let seconds = hour * 3600 + minute * 60 + second;
    (seconds < 86_400 && (offset || minute < 60 && second < 60))
        .then_some(seconds)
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
