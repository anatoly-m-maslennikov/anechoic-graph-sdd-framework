pub(crate) mod declared_content;
pub mod delta;
mod evidence;
pub(crate) mod frames;
mod header_projection;
pub(crate) mod native;
mod projection;
pub(crate) mod startup;

use evidence::{Issue, stage_atom, stage_carrier};

use crate::database::{Connection, Result};
use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, BTreeSet},
    path::Path,
};

pub enum CaptureMode<'a> {
    Complete,
    AdmittedComplete(&'a crate::typed_publication::Binding),
    Startup {
        cold: Option<(&'a str, &'a str, &'a str)>,
        root: &'a Path,
        selection: Option<&'a startup::Selection>,
        admitted: Option<&'a crate::typed_publication::Binding>,
    },
}

pub fn publish(
    conn: &Connection,
    model_path: &str,
    mut frames: impl Iterator<Item = Result<Vec<u8>>>,
    mode: CaptureMode<'_>,
) -> Result<Option<BTreeSet<String>>> {
    let raw_header = frames.next().ok_or("Missing Atom capture header")??;
    let header: Value = serde_json::from_slice(&raw_header)?;
    if header[0] == "discovery_error" {
        return Err(discovery_error(&header[1], frames)?);
    }
    let domains = startup::StatusDomains::from_header(&raw_header)?;
    let (root, selection, admitted) = match mode {
        CaptureMode::Startup {
            root,
            selection,
            admitted,
            ..
        } => (root, selection, admitted),
        CaptureMode::AdmittedComplete(binding) => (
            &*binding.selection.root,
            Some(&binding.selection),
            Some(binding),
        ),
        CaptureMode::Complete if domains.is_none() => (
            Path::new(model_path)
                .parent()
                .ok_or("Capture Model has no fixture root")?,
            None,
            None,
        ),
        CaptureMode::Complete => return Err("Unsupported Atom capture header".into()),
    };
    if let Some(binding) = admitted
        && domains.as_ref() != Some(&binding.status_domains)
    {
        return Err("Atom capture differs from admitted Status domains".into());
    }
    let mut native = admitted
        .map(|binding| native::Native::load(conn, binding))
        .transpose()?
        .flatten();
    let mut atoms = BTreeMap::new();
    let mut containment = BTreeMap::new();
    let mut hashes = BTreeMap::new();
    let mut versions = BTreeMap::new();
    let mut errors = BTreeMap::new();
    let mut rejected = BTreeMap::new();
    let mut templates = BTreeMap::new();
    let mut issues: Vec<Issue> = Vec::new();
    let mut complete = false;
    let mut deferred = None;
    for raw in frames.by_ref() {
        let raw = raw?;
        let frame: Value = serde_json::from_slice(&raw)?;
        if frame.is_null() {
            complete = matches!(mode, CaptureMode::Startup { .. }) || frames.next().is_none();
            break;
        }
        let [kind, record] = frame.as_array().ok_or("Invalid Atom frame")?.as_slice() else {
            return Err("Invalid Atom frame width".into());
        };
        let (table, key, value) = match kind.as_str() {
            Some("atoms") if native.is_some() => {
                let path = record["source_path"]
                    .as_str()
                    .ok_or("Invalid Atom frame identity")?;
                let atom = native.as_mut().unwrap().spool(path, record, &raw)?;
                insert(&mut atoms, path, atom)?;
                continue;
            }
            Some("atoms") => (&mut atoms, &record["source_path"], record),
            Some("carrier_hashes") => (&mut hashes, &record[0], &record[1]),
            Some("containment") => (&mut containment, &record["source_ref"], record),
            Some("errors") => (&mut errors, &record[0], &record[1]),
            Some("classified_templates") => (&mut templates, &record[0], &record[1]),
            Some("rejected_duplicates") => (&mut rejected, &record[0], &record[1]),
            Some("ingestion_issues") => {
                issues.push(serde_json::from_value(record.clone())?);
                continue;
            }
            Some("deferred_archives") => {
                if matches!(
                    mode,
                    CaptureMode::Complete | CaptureMode::AdmittedComplete(_)
                ) {
                    return Err(Box::new(InvalidCapture(
                        "Atom rebuild requires a complete capture",
                    )));
                }
                let paths: Vec<String> = serde_json::from_value(record.clone())?;
                let scopes: BTreeSet<_> = paths.iter().cloned().collect();
                if deferred.is_some() || scopes.len() != paths.len() {
                    return Err("Invalid deferred Archive coverage".into());
                }
                for scope in &scopes {
                    validate_path(scope, false)?;
                    if scope.rsplit('/').next() != Some("09_archived") {
                        return Err("Invalid deferred Archive directory".into());
                    }
                }
                deferred = Some(scopes);
                continue;
            }
            Some("versions") => {
                let path = record[0].as_str().ok_or("Invalid Atom carrier path")?;
                let relative = Path::new(path)
                    .strip_prefix(root)?
                    .to_str()
                    .ok_or("Invalid relative Atom path")?;
                insert(&mut versions, relative, parse_version(&record[1])?)?;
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

    if let Some(selection) = selection {
        selection.check_manifest(&atoms)?;
    }
    let cold = if let CaptureMode::Startup {
        cold: Some((generation, instance, model)),
        ..
    } = mode
    {
        let mut manifests = atoms.iter().filter(|(_, atom)| {
            atom["status_group"] == "Current"
                && atom["header_json"]["context"]["template"] == "project_manifest"
        });
        let (path, manifest) = manifests.next().ok_or("Missing startup Project Manifest")?;
        if manifests.next().is_some() || is_archive(path) || manifest["status_group"] != "Current" {
            return Err("Invalid startup Project Manifest".into());
        }
        let reference = manifest["ref"]
            .as_str()
            .ok_or("Missing Manifest reference")?;
        let edge = containment
            .get(reference)
            .ok_or("Missing Manifest containment")?;
        let summary = if let Some(native) = &native {
            native::manifest_summary(conn, &native.record(path)?)?
        } else {
            projection::manifest_summary(conn, manifest)?
        };
        startup::initialize(conn, generation, instance, model, manifest, edge, &summary)?;
        if admitted.is_some() {
            startup::seed_components(conn)?;
        }
        if let Some(native) = &native {
            native.create_edges(conn)?;
        }
        Some((
            path.as_str(),
            manifest["id"].as_str().ok_or("Missing Manifest identity")?,
        ))
    } else {
        None
    };
    let committed_rows = committed_carriers(conn)?;
    let committed: BTreeMap<_, _> = committed_rows
        .iter()
        .map(|row| {
            Ok((
                row[0].as_str().ok_or("Invalid committed Atom path")?,
                (
                    row[1].as_str(),
                    row[2].as_bool().ok_or("Invalid Atom admission flag")?,
                ),
            ))
        })
        .collect::<Result<_>>()?;
    if deferred.is_some() && committed.keys().any(|path| is_archive(path)) {
        return Err("Retained Atom generation requires a complete startup capture".into());
    }
    let manifests = conn.read_in_transaction(
        "SELECT relative_path, atom_id FROM stg.atoms WHERE admitted AND status_group = 'Current'
         AND json_extract_string(parsed, '$.header_json.context.template') = 'project_manifest'",
    )?;
    let (manifest_path, manifest_id) = if let Some(cold) = cold {
        cold
    } else {
        let [manifest] = manifests.as_slice() else {
            return Err("Invalid Project Manifest basis".into());
        };
        let path = manifest[0]
            .as_str()
            .ok_or("Invalid Project Manifest path")?;
        if hashes.get(path).and_then(Value::as_str)
            != committed.get(path).and_then(|(digest, _)| *digest)
        {
            return Err("Project Manifest changed in standalone capture".into());
        }
        (
            path,
            manifest[1]
                .as_str()
                .ok_or("Invalid Project Manifest identity")?,
        )
    };
    let (prefix, _) = manifest_id
        .split_once("-S-")
        .ok_or("Invalid Project Manifest identity")?;
    if let Some(scopes) = &deferred {
        let control = match admitted {
            Some(binding) => &binding.selection.control_relative,
            None => Path::new(manifest_path)
                .parent()
                .ok_or("Missing Manifest directory")?,
        };
        if scopes.iter().any(|scope| {
            !Path::new(scope).starts_with(control)
                || admitted.is_some_and(|binding| !binding.source_path(scope))
        }) {
            return Err("Deferred Archive directory is outside the fixture control root".into());
        }
    }
    if containment.len() != atoms.len() {
        return Err("Inconsistent Atom carrier frames".into());
    }
    let paths: BTreeSet<_> = hashes
        .keys()
        .chain(versions.keys())
        .chain(errors.keys())
        .map(String::as_str)
        .collect();
    for path in &paths {
        validate_path(path, false)?;
        if admitted.is_some_and(|binding| !binding.source_path(path)) {
            return Err("Atom carrier is outside the admitted Project source scope".into());
        }
        if deferred.is_some() && is_archive(path) {
            return Err("Foreground capture contains an Archive carrier".into());
        }
        if !atoms.contains_key(*path) && !errors.contains_key(*path) {
            return Err("Carrier lacks admission or diagnostic evidence".into());
        }
        if let Some(digest) = hashes.get(*path)
            && !digest.as_str().is_some_and(valid_digest)
        {
            return Err("Invalid Atom digest".into());
        }
    }
    let rejected = evidence::duplicates(&rejected, &atoms, &errors, &issues)?;
    if templates
        .iter()
        .any(|(path, kind)| !errors.contains_key(path) || !kind.is_string())
    {
        return Err("Classified replicas require diagnosed carrier evidence".into());
    }
    let mut refs = BTreeSet::new();
    for (path, atom) in &atoms {
        validate_path(path, false)?;
        if let Some(domains) = &domains {
            domains.check_atom(atom)?;
        }
        let hash = hashes
            .get(path)
            .and_then(Value::as_str)
            .ok_or("Missing Atom digest")?;
        if (atom["status_group"] == "Archived") != is_archive(path)
            || deferred.is_some() && is_archive(path)
            || errors.contains_key(path)
        {
            return Err("Atom carrier has inconsistent Archive or error classification".into());
        }
        let reference = atom["ref"].as_str().ok_or("Missing Atom reference")?;
        if atom["_source_sha256"] != hash
            || !versions.contains_key(path)
            || !containment.contains_key(reference)
            || !refs.insert(reference)
        {
            return Err("Atom frames disagree".into());
        }
    }
    if let Some(native) = &mut native {
        native.clear_carriers(conn)?;
        native.collect(conn, &atoms, &containment, &versions, prefix, None)?;
        native.persist_edges(conn)?;
    }
    let mut changed = false;
    for (&path, (_, admitted)) in &committed {
        if native.is_none() && *admitted && !atoms.contains_key(path) {
            projection::remove_atom(conn, path, prefix, false)?;
            changed = true;
        } else if native.is_none() && !admitted {
            conn.execute_write(
                "DELETE FROM stg.atoms WHERE relative_path = ?",
                &[json!(path)],
            )?;
            conn.execute_write(
                "DELETE FROM src.atom_carriers WHERE relative_path = ?",
                &[json!(path)],
            )?;
        }
    }
    for (path, error) in &errors {
        let diagnostic = error
            .as_str()
            .filter(|s| !s.is_empty())
            .ok_or("Invalid carrier diagnostic")?;
        if !issues
            .iter()
            .any(|issue| issue.relative_path.as_deref() == Some(path))
        {
            return Err("Rejected carrier has no ingestion issue".into());
        }
        stage_carrier(
            conn,
            path,
            hashes.get(path).and_then(Value::as_str),
            versions.get(path),
            templates.get(path).and_then(Value::as_str),
            issues
                .iter()
                .any(|issue| {
                    issue.relative_path.as_deref() == Some(path) && issue.code == "read_error"
                })
                .then_some(diagnostic),
        )?;
        if let Some((atom, edge)) = rejected.get(path.as_str()) {
            if let Some(domains) = &domains {
                domains.check_atom(atom)?;
            }
            if atom["_source_sha256"].as_str() != hashes.get(path).and_then(Value::as_str)
                || !versions.contains_key(path)
                || !hashes.contains_key(path)
                || (atom["status_group"] == "Archived") != is_archive(path)
            {
                return Err("Rejected duplicate carrier frames disagree".into());
            }
            stage_atom(conn, path, atom, edge, false)?;
        }
    }
    if let Some(native) = &native {
        native.materialize(conn, &atoms, &containment, &versions, &hashes)?;
    } else {
        for (path, atom) in &atoms {
            if !committed
                .get(path.as_str())
                .is_some_and(|(_, admitted)| *admitted)
            {
                let reference = atom["ref"].as_str().ok_or("Missing Atom reference")?;
                projection::register_reference(conn, reference)?;
            }
        }
        for (path, atom) in &atoms {
            let hash = hashes[path].as_str().ok_or("Invalid Atom digest")?;
            let reference = atom["ref"].as_str().ok_or("Missing Atom reference")?;
            let edge = &containment[reference];
            let version = &versions[path];
            match committed.get(path.as_str()).copied() {
                Some((Some(previous), true)) if previous == hash => continue,
                Some((_, true)) => {
                    projection::replace_summary(conn, path, atom, edge, version, hash, prefix)?
                }
                _ => projection::add_atom(
                    conn,
                    path,
                    atom,
                    edge,
                    version,
                    hash,
                    prefix,
                    if cold.is_some() {
                        projection::Admission::Startup {
                            manifest: path == manifest_path,
                        }
                    } else {
                        projection::Admission::Retained
                    },
                )?,
            }
            changed = true;
        }
    }
    if changed {
        // Current's native frontier also depends on its Model relation catalog.
        conn.exec("DELETE FROM internal.native_frontier")?;
    }
    if deferred.is_some()
        && issues
            .iter()
            .any(|issue| issue.relative_path.as_deref().is_some_and(is_archive))
    {
        return Err("Foreground capture contains an Archive diagnostic".into());
    }
    evidence::publish_issues(conn, &issues, deferred.is_some())?;
    if !admitted.is_some_and(|binding| binding.profile == crate::typed_publication::Profile::Native)
    {
        evidence::refresh_duplicate_audit(conn)?;
    }
    conn.exec("DELETE FROM ops.runtime_diagnostics WHERE operation = 'atom_publication'")?;
    Ok(deferred)
}

const COMMITTED_CARRIERS: &str = "SELECT c.relative_path, c.sha256, coalesce(s.admitted, false)
          FROM src.atom_carriers c LEFT JOIN stg.atoms s USING (relative_path)";

fn committed_carriers(conn: &Connection) -> Result<Vec<Vec<Value>>> {
    let mut rows = Vec::new();
    conn.scan_in_transaction(COMMITTED_CARRIERS, &[], |row| {
        rows.push(row);
        Ok(())
    })?;
    Ok(rows)
}

#[cfg(test)]
mod committed_scan_tests {
    use super::*;
    use crate::database::Database;

    #[test]
    fn complete_capture_carriers_match_and_exceed_read_limit() -> Result<()> {
        let database = Database::open(":memory:", "")?;
        let conn = database.connect()?;
        conn.exec(
            "CREATE SCHEMA src; CREATE SCHEMA stg;
            CREATE TABLE src.atom_carriers(relative_path VARCHAR, sha256 VARCHAR);
            CREATE TABLE stg.atoms(relative_path VARCHAR, admitted BOOLEAN);
            INSERT INTO src.atom_carriers SELECT 'a/' || i, 'hash' FROM range(100) t(i);
            INSERT INTO stg.atoms VALUES ('a/1', true), ('a/2', false)",
        )?;
        assert_eq!(
            committed_carriers(&conn)?,
            conn.read_in_transaction(COMMITTED_CARRIERS)?
        );
        conn.exec("INSERT INTO src.atom_carriers SELECT repeat('x', 180) || i, repeat('f', 64) FROM range(50000) t(i)")?;
        assert_eq!(
            conn.read_in_transaction(COMMITTED_CARRIERS)
                .unwrap_err()
                .to_string(),
            "read result exceeds limit"
        );
        assert_eq!(committed_carriers(&conn)?.len(), 50100);
        Ok(())
    }
}

#[derive(Debug)]
pub struct InvalidCapture(pub &'static str);

impl std::fmt::Display for InvalidCapture {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        formatter.write_str(self.0)
    }
}

impl std::error::Error for InvalidCapture {}

fn parse_version(value: &Value) -> Result<Value> {
    let tuple = &value["@"];
    let version = tuple[1]
        .as_array()
        .filter(|v| tuple[0] == "tuple" && v.len() == 5 && v.iter().all(|part| part.is_i64()))
        .ok_or("Invalid carrier version")?;
    Ok(Value::Array(version.clone()))
}

pub(crate) fn valid_digest(hash: &str) -> bool {
    hash.len() == 64
        && hash
            .bytes()
            .all(|c| c.is_ascii_hexdigit() && !c.is_ascii_uppercase())
}

fn is_archive(path: &str) -> bool {
    path.split('/').any(|part| part == "09_archived")
}

fn insert(rows: &mut BTreeMap<String, Value>, key: &str, value: Value) -> Result<()> {
    if key.is_empty() || rows.insert(key.to_owned(), value).is_some() {
        return Err("Missing or duplicate Atom frame identity".into());
    }
    Ok(())
}

fn discovery_error(
    value: &Value,
    mut frames: impl Iterator<Item = Result<Vec<u8>>>,
) -> Result<Box<DiscoveryFailure>> {
    let items = value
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
    if frames.next().transpose()?.as_deref() != Some(b"null") || frames.next().is_some() {
        return Err("Incomplete Atom discovery diagnostic".into());
    }
    Ok(Box::new(DiscoveryFailure {
        path: path.to_owned(),
        message: message.to_owned(),
    }))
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

pub(crate) fn validate_path(path: &str, root: bool) -> Result<()> {
    if root && path == "." {
        return Ok(());
    }
    if path.contains(['\\', '\0']) || path.split('/').any(|part| matches!(part, "" | "." | "..")) {
        return Err("Invalid Project-relative Atom path".into());
    }
    Ok(())
}

pub fn full_receipts(conn: &Connection, generation: &str) -> Result<()> {
    evidence::publish_generations(
        conn,
        generation,
        "full",
        json!(["."]),
        json!([]),
        &["."],
        &["."],
    )
}

pub fn startup_receipts(
    conn: &Connection,
    generation: &str,
    deferred: Option<BTreeSet<String>>,
) -> Result<()> {
    match deferred {
        Some(paths) => {
            conn.exec("DELETE FROM ops.source_generations WHERE scope = 'atoms_archive'")?;
            evidence::publish_generations(
                conn,
                generation,
                "foreground",
                json!(["."]),
                json!(paths),
                &["."],
                &[],
            )
        }
        None => full_receipts(conn, generation),
    }
}

pub(crate) fn refresh_issue_revisions(conn: &Connection) -> Result<()> {
    evidence::refresh_duplicate_audit(conn)
}

pub(crate) use evidence::{admit_revision_role, revision_role};
