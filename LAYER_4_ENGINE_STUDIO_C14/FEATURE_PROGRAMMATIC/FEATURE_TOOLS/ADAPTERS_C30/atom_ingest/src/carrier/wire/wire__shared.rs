//! Typed carrier syntax for Studio's C30 capture boundary.

use base64::{Engine, engine::general_purpose::STANDARD};
use serde_json::{Value as Json, json};

use super::{
    header::Value,
    scalar::{Issue, Scalar, Timestamp},
    syntax,
};

pub(crate) fn source(raw: &[u8]) -> Result<(&str, Json), Issue> {
    let (_, body, metadata) = syntax(raw, true)?;
    Ok((body, encode(metadata)))
}

fn encode(value: Value) -> Json {
    match value {
        Value::Scalar(value) => scalar(value),
        Value::Mapping(items) => json!({
            "mapping": items.into_iter().map(|(key, value)| {
                (key, encode(value))
            }).collect::<serde_json::Map<_, _>>()
        }),
        Value::Sequence(items) => {
            Json::Array(items.into_iter().map(encode).collect())
        }
        Value::Set(items) => json!({"set": items}),
        Value::Pairs(items) => json!({
            "pairs": items.into_iter().map(|(key, value)| {
                [encode(key), encode(value)]
            }).collect::<Vec<_>>()
        }),
    }
}

fn scalar(value: Scalar) -> Json {
    match value {
        Scalar::Text(text) => Json::String(text),
        Scalar::Null => Json::Null,
        Scalar::Boolean(value) => Json::Bool(value),
        Scalar::Integer(value) => json!(value),
        Scalar::LargeInteger(value) => json!({"integer": value.to_string()}),
        Scalar::Float(value) if value.is_finite() => json!(value),
        Scalar::Float(value) => json!({"float": value.to_string()}),
        Scalar::Timestamp(Timestamp::Date(value)) => {
            json!({"date": value.to_string()})
        }
        Scalar::Timestamp(Timestamp::Local(value)) => {
            json!({"datetime": value.to_string()})
        }
        Scalar::Timestamp(Timestamp::Offset(value)) => {
            json!({"datetime": format!("{}{}", value.naive_local(), value.offset())})
        }
        Scalar::Binary(value) => json!({"binary": STANDARD.encode(value)}),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sends_owned_types_and_unmodified_body() -> Result<(), Issue> {
        let (body, wire) = source(
            b"---\r\nwords: ['on', OFF]\r\nday: 2026-12-01\r\n---\r\nBody\r\n",
        )?;
        assert_eq!(body, "Body\r\n");
        assert_eq!(
            wire,
            json!({"mapping": {"words": ["on", false], "day": {"date": "2026-12-01"}}})
        );
        Ok(())
    }
}
