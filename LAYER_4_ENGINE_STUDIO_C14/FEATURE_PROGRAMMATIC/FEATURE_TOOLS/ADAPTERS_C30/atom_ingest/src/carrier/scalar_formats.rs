use std::sync::LazyLock;

use chrono::NaiveDate;
use regex::Regex;

pub(super) const DATE: &str = r"[0-9]{4}-[0-9]{2}-[0-9]{2}";
pub(super) const TIMESTAMP: &str = concat!(
    r"([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})",
    r"(?:[Tt]|[ \t]+)([0-9]{1,2}):([0-9]{2}):([0-9]{2})",
    r"(?:\.[0-9]*)?(?:[ \t]*(?:Z|[-+]([0-9]{1,2})(?::([0-9]{2}))?))?",
);

static TIMESTAMP_PARTS: LazyLock<Result<Regex, regex::Error>> =
    LazyLock::new(|| Regex::new(&format!(r"\A{TIMESTAMP}\z")));

pub(super) fn valid_timestamp(text: &str) -> bool {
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

pub(super) fn valid_binary(text: &str) -> bool {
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
