use crate::database::Result;
use serde_json::Value;
use std::io::Write;

pub fn row(stream: &mut impl Write, label: &str, values: &[Value]) -> Result<()> {
    write!(stream, "{label}[{}]:", values.len())?;
    if !values.is_empty() {
        stream.write_all(b" ")?;
    }
    for (index, value) in values.iter().enumerate() {
        if index > 0 {
            stream.write_all(b",")?;
        }
        match value {
            Value::String(value) => string(stream, value)?,
            Value::Number(number) => {
                let text = number.to_string();
                let text = text.strip_suffix(".0").unwrap_or(&text);
                stream.write_all(text.as_bytes())?;
            }
            Value::Bool(true) => stream.write_all(b"true")?,
            Value::Bool(false) => stream.write_all(b"false")?,
            Value::Null => stream.write_all(b"null")?,
            _ => return Err("TOON file delivery requires scalar rows".into()),
        }
    }
    Ok(())
}

fn string(stream: &mut impl Write, value: &str) -> Result<()> {
    let numeric = value.strip_prefix(['-', '+']).unwrap_or(value);
    let numeric =
        numeric.starts_with(|ch: char| ch.is_ascii_digit()) && numeric.parse::<f64>().is_ok();
    let quoted = value.is_empty()
        || value.trim() != value
        || numeric
        || matches!(value, "true" | "false" | "null")
        || value.starts_with(['-', '#'])
        || value
            .chars()
            .any(|ch| ch <= '\u{1f}' || "\":,[]{}\\".contains(ch));
    if !quoted {
        stream.write_all(value.as_bytes())?;
        return Ok(());
    }
    stream.write_all(b"\"")?;
    for ch in value.chars() {
        match ch {
            '"' => stream.write_all(b"\\\"")?,
            '\\' => stream.write_all(b"\\\\")?,
            '\n' => stream.write_all(b"\\n")?,
            '\r' => stream.write_all(b"\\r")?,
            '\t' => stream.write_all(b"\\t")?,
            c if c <= '\u{1f}' => write!(stream, "\\u{:04x}", u32::from(c))?,
            c => write!(stream, "{c}")?,
        }
    }
    stream.write_all(b"\"")?;
    Ok(())
}
