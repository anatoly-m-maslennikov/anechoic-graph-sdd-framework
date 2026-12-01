mod anchors;
#[path = "framing.rs"]
mod framing;
#[path = "header.rs"]
mod header;
mod input;
#[cfg(feature = "staging")]
#[path = "manifest_header.rs"]
mod manifest_header;
#[path = "scalar/scalar__shared.rs"]
mod scalar;
#[cfg(all(test, feature = "staging"))]
#[path = "carrier__tests/carrier_tests__shared.rs"]
mod tests;
#[path = "wire/wire__shared.rs"]
mod wire;
#[path = "yaml.rs"]
mod yaml;

#[cfg(feature = "staging")]
use std::path::Path;
use std::str;

#[cfg(feature = "staging")]
use sha2::{Digest, Sha256};

use header::Value;
use scalar::Issue;
pub(crate) use wire::source;

#[cfg(feature = "staging")]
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

fn syntax(raw: &[u8], studio: bool) -> Result<(&str, &str, Value), Issue> {
    let text = str::from_utf8(raw).map_err(|_| "CARRIER_INVALID")?;
    let Some((start, end, body_start)) = framing::bounds(raw, b'-') else {
        return Err(
            if raw.starts_with(b"+++")
                && framing::bounds(raw, b'+')
                    .is_some_and(|(start, end, _)| !studio || end >= start)
            {
                "CARRIER_UNSUPPORTED"
            } else {
                "CARRIER_INVALID"
            },
        );
    };
    if studio && end < start {
        return Err("CARRIER_INVALID");
    }
    let header = &text[start..end.max(start)];
    let metadata = yaml::parse(header)?;
    Ok((header, &text[body_start..], metadata))
}

#[cfg(feature = "staging")]
fn read(raw: &[u8]) -> Result<(&str, &str, Value), Issue> {
    let (header, body, metadata) = syntax(raw, false)?;
    metadata.check_groups()?;
    Ok((header, body, metadata))
}

#[cfg(feature = "staging")]
fn staging_issue(issue: Issue) -> Issue {
    match issue {
        "YAML_ALIAS" | "YAML_MERGE" | "YAML_LIMIT" => "YAML_UNSUPPORTED",
        "YAML_MAPPING_KEY" | "YAML_NOT_MAPPING" => "YAML_INVALID",
        other => other,
    }
}

#[cfg(feature = "staging")]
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
    row.issue = parsed.err().map(staging_issue);
    row
}

#[cfg(feature = "staging")]
pub(crate) fn manifest<'a>(
    raw: &'a [u8],
    file: &Path,
) -> Result<(&'a str, String), Issue> {
    let (_, body, metadata) = read(raw).map_err(staging_issue)?;
    Ok((
        body,
        manifest_header::manifest_id(&metadata, file)?.to_owned(),
    ))
}
