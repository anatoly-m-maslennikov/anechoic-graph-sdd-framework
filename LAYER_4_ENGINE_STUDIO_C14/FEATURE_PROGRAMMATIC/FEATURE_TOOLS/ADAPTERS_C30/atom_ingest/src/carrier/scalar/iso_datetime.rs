use chrono::{Datelike, NaiveDate};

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
        let (year, suffix) = date.as_bytes().split_at(4);
        if year == b"0000"
            || !year.iter().all(u8::is_ascii_digit)
            || !suffix.iter().all(|byte| {
                byte.is_ascii_digit() || matches!(byte, b'-' | b'W')
            })
        {
            continue;
        }
        let date = if monday.is_empty() {
            NaiveDate::parse_from_str(date, format)
        } else {
            NaiveDate::parse_from_str(&format!("{date}{monday}"), format)
        };
        let Ok(date) = date else {
            continue;
        };
        if !(1..=9999).contains(&date.year()) {
            continue;
        }
        let mut time = text[length..].chars();
        if time.next().is_none() || iso_clock(time.as_str(), date) {
            return true;
        }
    }
    false
}

fn iso_clock(text: &str, date: NaiveDate) -> bool {
    let clock = if let Some(zone) = text.find(['+', '-']) {
        if time_seconds(&text[zone + 1..], true).is_none() {
            return false;
        }
        &text[..zone]
    } else {
        text.strip_suffix('Z').unwrap_or(text)
    };
    time_seconds(clock, false).is_some_and(|seconds| {
        seconds < 86_400
            || date.succ_opt().is_some_and(|day| day.year() <= 9999)
    })
}

fn time_seconds(text: &str, offset: bool) -> Option<u32> {
    let (whole, fraction) =
        if let Some((whole, fraction)) = text.split_once(['.', ',']) {
            if !matches!(whole.len(), 6 | 8)
                || fraction.is_empty()
                || !fraction.bytes().all(|byte| byte.is_ascii_digit())
            {
                return None;
            }
            (whole, fraction)
        } else {
            (text, "")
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
    let valid = if offset {
        seconds < 86_400
    } else {
        minute < 60
            && second < 60
            && (seconds < 86_400
                || seconds == 86_400
                    && fraction.bytes().take(6).all(|byte| byte == b'0'))
    };
    valid.then_some(seconds)
}
