mod projection;

use crate::database::{Connection, Result};
use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, BTreeSet},
    path::Path,
};

pub fn publish<'a>(
    conn: &Connection,
    model_path: &str,
    mut frames: impl Iterator<Item = &'a [u8]>,
) -> Result<()> {
    let header = frames
        .next()
        .map(serde_json::from_slice::<Value>)
        .transpose()?;
    if let Some(header) = &header
        && header[0] == "discovery_error"
    {
        let items = header[1]
            .as_array()
            .ok_or("Invalid Atom discovery diagnostic")?;
        let [path, message] = items.as_slice() else {
            return Err("Invalid Atom discovery diagnostic".into());
        };
        let path = path.as_str().ok_or("Invalid Atom discovery path")?;
        validate_path(path, true)?;
        let message = message
            .as_str()
            .filter(|value| !value.is_empty())
            .ok_or("Invalid Atom discovery diagnostic")?;
        if frames.next() != Some(b"null") || frames.next().is_some() {
            return Err("Incomplete Atom discovery diagnostic".into());
        }
        return Err(Box::new(DiscoveryFailure {
            path: path.to_owned(),
            message: message.to_owned(),
        }));
    }
    if header != Some(json!(["status_domains", null])) {
        return Err("Unsupported Atom capture header".into());
    }
    let root = Path::new(model_path)
        .parent()
        .ok_or("Capture Model has no fixture root")?;
    let mut atoms = BTreeMap::new();
    let mut containment = BTreeMap::new();
    let mut hashes = BTreeMap::new();
    let mut versions = BTreeMap::new();
    let mut complete = false;
    for frame in frames.by_ref() {
        let frame: Value = serde_json::from_slice(frame)?;
        if frame.is_null() {
            complete = frames.next().is_none();
            break;
        }
        let [kind, record] = frame.as_array().ok_or("Invalid Atom frame")?.as_slice() else {
            return Err("Invalid Atom frame width".into());
        };
        let (table, key, value) = match kind.as_str() {
            Some("atoms") => (&mut atoms, &record["source_path"], record),
            Some("carrier_hashes") => (&mut hashes, &record[0], &record[1]),
            Some("containment") => (&mut containment, &record["source_ref"], record),
            Some("versions") => {
                let path = record[0].as_str().ok_or("Invalid Atom carrier path")?;
                let relative = Path::new(path)
                    .strip_prefix(root)?
                    .to_str()
                    .ok_or("Invalid relative Atom path")?;
                let tuple = &record[1]["@"];
                let version = tuple[1]
                    .as_array()
                    .filter(|v| {
                        tuple[0] == "tuple" && v.len() == 5 && v.iter().all(|part| part.is_i64())
                    })
                    .ok_or("Invalid carrier version")?;
                insert(&mut versions, relative, Value::Array(version.clone()))?;
                continue;
            }
            _ => return Err("Unsupported Atom capture frame".into()),
        };
        insert(
            table,
            key.as_str().ok_or("Invalid Atom frame identity")?,
            value.clone(),
        )?;
    }
    if !complete {
        return Err("Incomplete Atom capture or trailing frames".into());
    }

    let committed_rows =
        conn.read_in_transaction("SELECT relative_path, sha256 FROM src.atom_carriers")?;
    let committed: BTreeMap<_, _> = committed_rows
        .iter()
        .map(|row| {
            Ok((
                row[0].as_str().ok_or("Invalid committed Atom path")?,
                row[1]
                    .as_str()
                    .ok_or("Standalone Atom capture requires an admitted carrier basis")?,
            ))
        })
        .collect::<Result<_>>()?;
    let manifests = conn.read_in_transaction(
        "SELECT relative_path, atom_id FROM stg.atoms WHERE admitted
         AND json_extract_string(parsed, '$.header_json.context.template') = 'project_manifest'",
    )?;
    let [manifest] = manifests.as_slice() else {
        return Err("Invalid Project Manifest basis".into());
    };
    let manifest_path = manifest[0]
        .as_str()
        .ok_or("Invalid Project Manifest path")?;
    let prefix = manifest[1]
        .as_str()
        .and_then(|id| id.split_once("-S-"))
        .map(|(prefix, _)| prefix)
        .ok_or("Invalid Project Manifest identity")?;
    if hashes.get(manifest_path).and_then(Value::as_str) != committed.get(manifest_path).copied() {
        return Err("Project Manifest changed in standalone capture".into());
    }
    if atoms.len() != hashes.len()
        || versions.len() != hashes.len()
        || containment.len() != atoms.len()
    {
        return Err("Inconsistent Atom carrier frames".into());
    }
    let mut refs = BTreeSet::new();
    for (path, atom) in &atoms {
        validate_path(path, false)?;
        let hash = hashes
            .get(path)
            .and_then(Value::as_str)
            .filter(|hash| {
                hash.len() == 64
                    && hash
                        .bytes()
                        .all(|c| c.is_ascii_hexdigit() && !c.is_ascii_uppercase())
            })
            .ok_or("Invalid Atom digest")?;
        let reference = atom["ref"].as_str().ok_or("Missing Atom reference")?;
        if atom["_source_sha256"] != hash
            || !versions.contains_key(path)
            || !containment.contains_key(reference)
            || !refs.insert(reference)
        {
            return Err("Atom frames disagree".into());
        }
    }
    let mut changed = false;
    for path in committed
        .keys()
        .copied()
        .filter(|path| !atoms.contains_key(*path))
    {
        projection::remove_atom(conn, path, prefix)?;
        changed = true;
    }
    for (path, atom) in atoms {
        let hash = hashes[&path].as_str().ok_or("Invalid Atom digest")?;
        let reference = atom["ref"].as_str().ok_or("Missing Atom reference")?;
        let edge = &containment[reference];
        let version = &versions[&path];
        match committed.get(path.as_str()).copied() {
            Some(previous) if previous == hash => continue,
            Some(_) => {
                projection::replace_summary(conn, &path, &atom, edge, version, hash, prefix)?
            }
            None => projection::add_atom(conn, &path, &atom, edge, version, hash, prefix)?,
        }
        changed = true;
    }
    if changed {
        // Current's native frontier also depends on its Model relation catalog.
        conn.exec("DELETE FROM internal.native_frontier")?;
    }
    conn.exec("DELETE FROM ops.ingestion_issues_atoms WHERE attempted")?;
    conn.exec("DELETE FROM ops.runtime_diagnostics WHERE operation = 'atom_publication'")?;
    Ok(())
}

fn insert(rows: &mut BTreeMap<String, Value>, key: &str, value: Value) -> Result<()> {
    if key.is_empty() || rows.insert(key.to_owned(), value).is_some() {
        return Err("Missing or duplicate Atom frame identity".into());
    }
    Ok(())
}

#[derive(Debug)]
pub struct DiscoveryFailure {
    path: String,
    message: String,
}

impl std::fmt::Display for DiscoveryFailure {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        formatter.write_str(&self.message)
    }
}

impl std::error::Error for DiscoveryFailure {}

impl DiscoveryFailure {
    pub fn record(&self, conn: &Connection) -> Result<()> {
        conn.transaction(|| {
            conn.execute_write(
                "INSERT INTO ops.ingestion_issues_atoms
                    (ordinal, relative_path, code, message, atom_ref, related_paths, attempted, stage)
                 SELECT least(coalesce(min(ordinal), 0), 0) - 1, ?, 'discovery_error', ?, NULL, [], true, 'discovery'
                 FROM ops.ingestion_issues_atoms HAVING NOT EXISTS (
                     SELECT 1 FROM ops.ingestion_issues_atoms
                     WHERE attempted AND relative_path = ? AND code = 'discovery_error' AND message = ?
                 )",
                &[json!(self.path), json!(self.message), json!(self.path), json!(self.message)],
            )?;
            conn.execute_write(
                "INSERT OR REPLACE INTO ops.runtime_diagnostics VALUES (
                    'atom_publication', 'AtomDiscoveryError', ?, current_timestamp
                 )",
                &[json!(self.message)],
            )
        })
    }
}

fn validate_path(path: &str, root: bool) -> Result<()> {
    if root && path == "." {
        return Ok(());
    }
    if path.contains(['\\', '\0']) || path.split('/').any(|part| matches!(part, "" | "." | "..")) {
        return Err("Invalid Project-relative Atom path".into());
    }
    Ok(())
}
