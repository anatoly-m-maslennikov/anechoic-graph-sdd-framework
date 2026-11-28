#[path = "framing.rs"]
mod framing;
#[path = "header.rs"]
mod header;
#[path = "scalar_formats.rs"]
mod scalar_formats;
#[cfg(test)]
#[path = "carrier__tests/carrier_tests__shared.rs"]
mod tests;
#[path = "yaml.rs"]
mod yaml;
#[path = "yaml_scalar.rs"]
mod yaml_scalar;

use std::str;

use sha2::{Digest, Sha256};

use header::Value;
use yaml_scalar::Issue;

#[derive(Default)]
pub(crate) struct Carrier<'a> {
    pub(crate) atom_id: Option<String>,
    pub(crate) status: Option<String>,
    pub(crate) version: Option<i64>,
    pub(crate) header: Option<&'a str>,
    pub(crate) body: Option<&'a str>,
    pub(crate) sha256: Option<String>,
    pub(crate) issue: Option<&'static str>,
}

fn read(raw: &[u8]) -> Result<(&str, &str, Value), Issue> {
    let text = str::from_utf8(raw).map_err(|_| "CARRIER_INVALID")?;
    let Some((start, end, body_start)) = framing::bounds(raw, b'-') else {
        return Err(
            if raw.starts_with(b"+++") && framing::bounds(raw, b'+').is_some()
            {
                "CARRIER_UNSUPPORTED"
            } else {
                "CARRIER_INVALID"
            },
        );
    };
    let header = &text[start..end.max(start)];
    Ok((header, &text[body_start..], yaml::parse(header)?))
}

pub(crate) fn parse(raw: &[u8]) -> Carrier<'_> {
    let mut row = Carrier {
        sha256: Some(format!("{:x}", Sha256::digest(raw))),
        ..Carrier::default()
    };
    let parsed = (|| -> Result<(), Issue> {
        let (header, body, metadata) = read(raw)?;
        let atom_id = metadata.identity()?;
        let status =
            metadata.grouped("state", "status")?.and_then(Value::text);
        row.version = metadata
            .grouped("state", "version")?
            .and_then(Value::integer);
        row.atom_id = atom_id.map(str::to_owned);
        row.status = status.map(str::to_owned);
        row.header = Some(header);
        row.body = Some(body);
        Ok(())
    })();
    row.issue = parsed.err();
    row
}

pub(crate) fn manifest(raw: &[u8]) -> Result<(&str, String), Issue> {
    let (_, body, metadata) = read(raw)?;
    let required = "invalid Active Tier -1 Project Manifest header";
    let context = metadata.get("context").ok_or(required)?;
    let state = metadata.get("state").ok_or(required)?;
    if context.get("template").and_then(Value::text)
        != Some("project_manifest")
        || state.get("status").and_then(Value::text) != Some("active")
        || metadata.grouped("state", "status")?.and_then(Value::text)
            != Some("active")
        || metadata
            .grouped("state", "version")?
            .and_then(Value::integer)
            .is_none_or(|version| version < 1)
        || metadata
            .grouped("context", "tier")?
            .and_then(Value::integer)
            != Some(-1)
    {
        return Err(required);
    }
    let container = metadata
        .grouped("context", "container")?
        .and_then(Value::mapping)
        .ok_or(required)?;
    if container.len() != 1
        || container
            .get("component")
            .and_then(Value::text)
            .is_none_or(|component| component.trim().is_empty())
    {
        return Err(required);
    }
    let id = metadata.identity()?.ok_or(required)?;
    Ok((body, id.to_owned()))
}
