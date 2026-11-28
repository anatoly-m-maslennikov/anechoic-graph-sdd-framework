mod anchors;
#[path = "framing.rs"]
mod framing;
#[path = "header.rs"]
mod header;
mod input;
#[path = "manifest_header.rs"]
mod manifest_header;
#[path = "scalar/scalar__shared.rs"]
mod scalar;
#[cfg(test)]
#[path = "carrier__tests/carrier_tests__shared.rs"]
mod tests;
#[path = "yaml.rs"]
mod yaml;

use std::{path::Path, str};

use sha2::{Digest, Sha256};

use header::Value;
use scalar::Issue;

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
    let metadata = yaml::parse(header)?;
    metadata.check_groups()?;
    Ok((header, &text[body_start..], metadata))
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

pub(crate) fn manifest<'a>(
    raw: &'a [u8],
    file: &Path,
) -> Result<(&'a str, String), Issue> {
    let (_, body, metadata) = read(raw)?;
    Ok((
        body,
        manifest_header::manifest_id(&metadata, file)?.to_owned(),
    ))
}
