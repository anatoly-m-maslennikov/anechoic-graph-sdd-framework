use super::*;
use serde::Deserialize;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Submission {
    instance_id: String,
    model_pin: (String, String, String),
    epoch: u64,
    operation: String,
    paths: Vec<String>,
    archive: bool,
    selection: Value,
}

#[derive(Default)]
struct Delta {
    scopes: BTreeSet<String>,
    addressed: BTreeSet<String>,
    reused: BTreeSet<String>,
    removed: BTreeSet<String>,
    candidates: BTreeMap<String, Value>,
    versions: BTreeMap<String, Value>,
    hashes: BTreeMap<String, Value>,
}

#[derive(Debug)]
pub struct Stale(&'static str);

impl std::fmt::Display for Stale {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        formatter.write_str(self.0)
    }
}
impl std::error::Error for Stale {}

const SCOPE_CHANGED: &str = "Archive publication scope has changed";

pub fn complete(
    conn: &Connection,
    generation: &str,
    instance: &str,
    header: &str,
    stream: &[u8],
) -> Result<u64> {
    let header: Submission = serde_json::from_str(header)?;
    if header.instance_id != instance || !header.selection.is_null() {
        return Err("Publication Project or Model binding differs".into());
    }
    if !header.archive || header.operation != "capture_delta" {
        return Err("Standalone Atom publication requires a pending Archive delta".into());
    }
    let totals = conn.read_in_transaction(
        "SELECT model_sha256, deferred FROM ops.source_generations WHERE scope = 'atoms'",
    )?;
    let [totals] = totals.as_slice() else {
        return Err("Atom generation is unavailable".into());
    };
    if totals[0] != header.model_pin.1 {
        return Err("Publication Project or Model binding differs".into());
    }
    let paths: BTreeSet<_> = header.paths.iter().map(String::as_str).collect();
    if paths.len() != header.paths.len() || paths.is_empty() {
        return Err(Box::new(Stale(SCOPE_CHANGED)));
    }
    for path in &paths {
        validate_path(path, false)?;
        if path.rsplit('/').next() != Some("09_archived") {
            return Err("Invalid pending Archive directory".into());
        }
    }
    let pending = totals[1].as_array().ok_or("Archive basis is unavailable")?;
    let pending_paths: BTreeSet<_> = pending
        .iter()
        .map(|value| {
            value
                .as_str()
                .ok_or_else(|| "Invalid pending Archive path".into())
        })
        .collect::<Result<_>>()?;
    conn.exec("CREATE TABLE IF NOT EXISTS ops.c115_rebuild_basis (
        singleton BOOLEAN PRIMARY KEY CHECK (singleton), atom_epoch UBIGINT NOT NULL, graph_epoch UBIGINT NOT NULL
    )")?;
    conn.exec("INSERT INTO ops.c115_rebuild_basis VALUES (true, 1, 0) ON CONFLICT DO NOTHING")?;
    if conn.read_in_transaction("SELECT atom_epoch FROM ops.c115_rebuild_basis")?
        != vec![vec![json!(header.epoch)]]
    {
        return Err(Box::new(Stale("Atom publication basis has changed")));
    }
    if paths != pending_paths {
        return Err(Box::new(Stale(SCOPE_CHANGED)));
    }
    let delta = Delta::read(stream)?;
    if paths != delta.scopes.iter().map(String::as_str).collect()
        || delta.addressed.iter().any(|path| !covered(path, &paths))
    {
        return Err("Capture delta differs from the requested scopes".into());
    }
    let existing = conn.read_in_transaction(
        "SELECT c.relative_path, c.sha256, c.observed_version, s.admitted, s.exact_ref
         FROM src.atom_carriers c LEFT JOIN stg.atoms s USING (relative_path)",
    )?;
    let prior: BTreeMap<_, _> = existing
        .iter()
        .map(|row| {
            Ok((
                row[0].as_str().ok_or("Invalid committed carrier path")?,
                row,
            ))
        })
        .collect::<Result<_>>()?;
    let manifest = conn.read_in_transaction(
        "SELECT relative_path, atom_id FROM stg.atoms WHERE admitted
         AND json_extract_string(parsed, '$.header_json.context.template') = 'project_manifest'",
    )?;
    let [manifest] = manifest.as_slice() else {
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
    let manifest_version = delta
        .versions
        .get(manifest_path)
        .ok_or("Archive capture lacks the Manifest version witness")?;
    if &prior
        .get(manifest_path)
        .ok_or("Manifest carrier unavailable")?[2]
        != manifest_version
        || delta
            .versions
            .keys()
            .any(|name| name != manifest_path && !delta.addressed.contains(name))
        || delta
            .hashes
            .keys()
            .any(|name| !delta.addressed.contains(name))
    {
        return Err("Archive capture has an unaddressed change".into());
    }

    let dispositions = delta
        .candidates
        .keys()
        .chain(&delta.removed)
        .chain(&delta.reused);
    let count = dispositions.clone().count();
    let disposed: BTreeSet<_> = dispositions.map(String::as_str).collect();
    if count != disposed.len()
        || disposed != delta.addressed.iter().map(String::as_str).collect()
        || prior
            .keys()
            .any(|path| covered(path, &paths) && !disposed.contains(path))
    {
        return Err("Archive capture has incomplete or conflicting carrier dispositions".into());
    }
    for path in &delta.reused {
        let row = prior
            .get(path.as_str())
            .ok_or("Reusable Archive carrier is unavailable")?;
        if delta.hashes.get(path) != Some(&row[1]) || delta.versions.get(path) != Some(&row[2]) {
            return Err("Reusable Archive carrier changed".into());
        }
    }
    let mut revisions: BTreeSet<_> = prior
        .iter()
        .filter_map(|(&path, row)| {
            (!delta.removed.contains(path) && !delta.candidates.contains_key(path))
                .then_some(row[4].as_str())
                .flatten()
        })
        .collect();
    for (path, pair) in &delta.candidates {
        let (atom, _) = carrier(pair)?;
        let exact = atom["_exact_ref"]
            .as_str()
            .ok_or("Invalid Archive revision")?;
        if !revisions.insert(exact)
            || atom["source_path"] != path.as_str()
            || atom["status_group"] != "Archived"
        {
            return Err("Archive delta requires distinct Archived revisions".into());
        }
        if prior
            .get(path.as_str())
            .is_some_and(|row| row[3] != true || row[4] != exact)
        {
            return Err("Archive delta cannot replace a different admission identity".into());
        }
    }
    let replaced: Vec<_> = delta
        .candidates
        .keys()
        .chain(&delta.removed)
        .cloned()
        .collect();
    for path in &delta.removed {
        if let Some(row) = prior.get(path.as_str()) {
            if row[3] == true {
                projection::remove_atom(conn, path, prefix)?;
            } else {
                return Err("Archive delta cannot remove a previously rejected carrier".into());
            }
        }
    }
    for (path, pair) in &delta.candidates {
        if !prior.contains_key(path.as_str()) {
            let (atom, _) = carrier(pair)?;
            projection::register_reference(
                conn,
                atom["ref"].as_str().ok_or("Invalid Archive reference")?,
            )?;
        }
    }
    for (path, pair) in delta.candidates {
        let (atom, edge) = carrier(&pair)?;
        let hash = delta
            .hashes
            .get(&path)
            .and_then(Value::as_str)
            .filter(|hash| valid_digest(hash))
            .ok_or("Archive candidate lacks a valid digest")?;
        let version = delta
            .versions
            .get(&path)
            .ok_or("Archive candidate lacks a version witness")?;
        if atom["_source_sha256"] != hash {
            return Err("Archive candidate digests differ".into());
        }
        match prior.get(path.as_str()) {
            Some(row) if row[1] == hash => {}
            Some(_) => projection::replace_summary(conn, &path, atom, edge, version, hash, prefix)?,
            None => projection::add_atom(conn, &path, atom, edge, version, hash, prefix)?,
        }
    }
    conn.exec("DELETE FROM internal.native_frontier")?;
    evidence::refresh_duplicate_audit(conn)?;
    let coverage = json!(serde_json::to_string(&paths)?);
    conn.execute_write(
        "DELETE FROM ops.ingestion_issues_atoms i WHERE i.attempted AND EXISTS (
            SELECT 1 FROM unnest(?::JSON::VARCHAR[]) t(p)
            WHERE i.relative_path = p OR starts_with(i.relative_path, p || '/')
         )",
        std::slice::from_ref(&coverage),
    )?;
    conn.execute_write(
        "DELETE FROM ops.ingestion_issues_atoms WHERE NOT attempted
         AND list_contains(?::JSON::VARCHAR[], relative_path)",
        &[json!(serde_json::to_string(&replaced)?)],
    )?;
    conn.exec("DELETE FROM ops.runtime_diagnostics WHERE operation = 'atom_publication'")?;
    conn.execute_write(
        "UPDATE ops.source_generations SET generation = ?::UUID, capture_mode = 'archive',
           coverage = ?::JSON::VARCHAR[], deferred = [],
           carrier_count = (SELECT count(*) FROM src.atom_carriers),
           parsed_count = (SELECT count(*) FROM stg.atoms),
           issue_count = (SELECT count(*) FROM ops.ingestion_issues_atoms WHERE NOT attempted)
           WHERE scope = 'atoms'",
        &[json!(generation), coverage.clone()],
    )?;
    conn.execute_write(
        "INSERT OR REPLACE INTO ops.source_generations
         SELECT 'atoms_archive', generation, manifest_sha256, model_sha256, 'archive',
           (SELECT count(*) FROM src.atom_carriers WHERE list_contains(string_split(relative_path, '/'), '09_archived')),
           (SELECT count(*) FROM stg.atoms WHERE list_contains(string_split(relative_path, '/'), '09_archived')),
           (SELECT count(*) FROM ops.ingestion_issues_atoms WHERE NOT attempted
             AND list_contains(string_split(relative_path, '/'), '09_archived')),
           ?::JSON::VARCHAR[], []
         FROM ops.source_generations WHERE scope = 'atoms'",
        &[coverage],
    )?;
    conn.exec("UPDATE ops.c115_rebuild_basis SET atom_epoch = atom_epoch + 1")?;
    header
        .epoch
        .checked_add(1)
        .ok_or_else(|| "Atom epoch overflow".into())
}

impl Delta {
    fn read(stream: &[u8]) -> Result<Self> {
        let stream = stream
            .strip_suffix(b"\n")
            .ok_or("Incomplete Archive capture")?;
        let mut frames = stream.split(|byte| *byte == b'\n');
        let mut delta = Self::default();
        for frame in frames.by_ref() {
            let frame: Value = serde_json::from_slice(frame)?;
            if frame.is_null() {
                if frames.next().is_none() {
                    return Ok(delta);
                }
                return Err("Trailing Archive capture frames".into());
            }
            let [field, value] = frame
                .as_array()
                .ok_or("Invalid Archive capture frame")?
                .as_slice()
            else {
                return Err("Invalid Archive capture frame".into());
            };
            match field.as_str() {
                Some("scopes" | "addressed" | "removed" | "reused") => {
                    let path = value.as_str().ok_or("Invalid Archive frame path")?;
                    validate_path(path, false)?;
                    let items = match field.as_str() {
                        Some("scopes") => &mut delta.scopes,
                        Some("addressed") => &mut delta.addressed,
                        Some("removed") => &mut delta.removed,
                        _ => &mut delta.reused,
                    };
                    if !items.insert(path.to_owned()) {
                        return Err("Duplicate Archive path".into());
                    }
                }
                Some("candidates" | "versions" | "hashes") => {
                    let path = value[0].as_str().ok_or("Invalid Archive carrier path")?;
                    validate_path(path, false)?;
                    match field.as_str() {
                        Some("candidates") => {
                            insert(&mut delta.candidates, path, value[1].clone())?
                        }
                        Some("versions") => {
                            insert(&mut delta.versions, path, parse_version(&value[1])?)?
                        }
                        _ => insert(&mut delta.hashes, path, value[1].clone())?,
                    }
                }
                _ => return Err("Archive delta only supports admitted carrier changes".into()),
            }
        }
        Err("Incomplete Archive capture".into())
    }
}

fn carrier(value: &Value) -> Result<(&Value, &Value)> {
    let tuple = value["@"][1]
        .as_array()
        .filter(|_| value["@"][0] == "tuple")
        .ok_or("Invalid Archive candidate")?;
    match tuple.as_slice() {
        [atom, containment] => Ok((atom, containment)),
        _ => Err("Invalid Archive candidate".into()),
    }
}

fn covered(path: &str, scopes: &BTreeSet<&str>) -> bool {
    scopes.iter().any(|scope| {
        path == *scope
            || path
                .strip_prefix(scope)
                .is_some_and(|suffix| suffix.starts_with('/'))
    })
}
