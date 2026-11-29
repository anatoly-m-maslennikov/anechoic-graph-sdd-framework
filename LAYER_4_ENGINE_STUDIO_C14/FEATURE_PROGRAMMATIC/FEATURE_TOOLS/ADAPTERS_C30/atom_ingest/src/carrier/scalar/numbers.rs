use std::borrow::Cow;

use num_bigint::BigInt;

use super::Scalar;

pub(super) fn integer(text: &str) -> Option<Scalar> {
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
    let digits = decimal_digits(digits.trim());
    // Bound the non-linear decimal and sexagesimal conversions.
    if base == 10 && digits.len() > 4_300 {
        return None;
    }
    if !digits.contains(':') {
        let signed = if negative {
            Cow::Owned(format!("-{digits}"))
        } else {
            Cow::Borrowed(digits.as_ref())
        };
        if let Ok(number) = i64::from_str_radix(&signed, base) {
            return Some(Scalar::Integer(number));
        }
    }
    let number = if base == 10 && digits.contains(':') {
        digits.split(':').try_fold(BigInt::from(0), |acc, part| {
            BigInt::parse_bytes(part.trim().as_bytes(), 10)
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

pub(super) fn float(text: &str) -> Option<f64> {
    let normalized = normalized_number(text);
    let text = decimal_digits(&normalized).to_ascii_lowercase();
    let digits = text.strip_prefix(['-', '+']).unwrap_or(&text);
    let value = match digits {
        ".inf" => f64::INFINITY,
        ".nan" => f64::NAN,
        digits if digits.contains(':') => {
            digits.split(':').try_fold(0.0, |acc, part| {
                part.trim()
                    .parse::<f64>()
                    .ok()
                    .map(|value| acc * 60.0 + value)
            })?
        }
        digits => digits.trim().parse().ok()?,
    };
    Some(if text.starts_with('-') { -value } else { value })
}

// Each start identifies ten Unicode 16 decimal digits in order.
const DECIMAL_START: &[u32] = &[
    0x660, 0x6F0, 0x7C0, 0x966, 0x9E6, 0xA66, 0xAE6, 0xB66, 0xBE6, 0xC66,
    0xCE6, 0xD66, 0xDE6, 0xE50, 0xED0, 0xF20, 0x1040, 0x1090, 0x17E0, 0x1810,
    0x1946, 0x19D0, 0x1A80, 0x1A90, 0x1B50, 0x1BB0, 0x1C40, 0x1C50, 0xA620,
    0xA8D0, 0xA900, 0xA9D0, 0xA9F0, 0xAA50, 0xABF0, 0xFF10, 0x104A0, 0x10D30,
    0x10D40, 0x11066, 0x110F0, 0x11136, 0x111D0, 0x112F0, 0x11450, 0x114D0,
    0x11650, 0x116C0, 0x116D0, 0x116DA, 0x11730, 0x118E0, 0x11950, 0x11BF0,
    0x11C50, 0x11D50, 0x11DA0, 0x11F50, 0x16130, 0x16A60, 0x16AC0, 0x16B50,
    0x16D70, 0x1CCF0, 0x1D7CE, 0x1D7D8, 0x1D7E2, 0x1D7EC, 0x1D7F6, 0x1E140,
    0x1E2F0, 0x1E4F0, 0x1E5F1, 0x1E950, 0x1FBF0,
];

fn decimal_digits(text: &str) -> Cow<'_, str> {
    if text.is_ascii() {
        return Cow::Borrowed(text);
    }
    Cow::Owned(
        text.chars()
            .map(|character| {
                let code = u32::from(character);
                let insertion =
                    DECIMAL_START.partition_point(|start| *start <= code);
                insertion
                    .checked_sub(1)
                    .map(|index| code - DECIMAL_START[index])
                    .filter(|offset| *offset < 10)
                    .map_or(character, |offset| {
                        char::from(b'0' + offset as u8)
                    })
            })
            .collect(),
    )
}
