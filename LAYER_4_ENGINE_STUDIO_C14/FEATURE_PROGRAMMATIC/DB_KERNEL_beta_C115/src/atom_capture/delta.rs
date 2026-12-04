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
    errors: BTreeMap<String, Value>,
    classified: BTreeMap<String, Value>,
    issues: Vec<Issue>,
}

#[derive(Debug)]
pub struct Stale(pub(crate) &'static str);

impl std::fmt::Display for Stale {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        formatter.write_str(self.0)
    }
}
impl std::error::Error for Stale {}

const SCOPE_CHANGED: &str = "Archive publication scope has changed";

pub fn publish(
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
    publish_capture(conn, generation, &header, stream, None)
}

#[allow(clippy::too_many_arguments)]
pub(crate) fn publish_admitted(
    conn: &Connection,
    generation: &str,
    binding: &crate::typed_publication::Binding,
    epoch: u64,
    paths: &[String],
    archive: bool,
    full: bool,
    stream: impl std::io::BufRead,
) -> Result<u64> {
    let header = Submission {
        instance_id: binding.selection.instance_id.clone(),
        model_pin: binding.model_pin.clone(),
        epoch,
        operation: (if full { "capture" } else { "capture_delta" }).to_owned(),
        paths: paths.to_vec(),
        archive,
        selection: Value::Null,
    };
    publish_capture(conn, generation, &header, stream, Some(binding))
}

fn publish_capture(
    conn: &Connection,
    generation: &str,
    header: &Submission,
    stream: impl std::io::BufRead,
    admitted: Option<&crate::typed_publication::Binding>,
) -> Result<u64> {
    let totals = conn.read_in_transaction(
        "SELECT model_sha256, deferred FROM ops.source_generations WHERE scope = 'atoms'",
    )?;
    let [totals] = totals.as_slice() else {
        return Err("Atom generation is unavailable".into());
    };
    if totals[0] != header.model_pin.1
        || !crate::publication::model_pin_matches(conn, &header.model_pin)?
    {
        return Err("Publication Project or Model binding differs".into());
    }
    let paths: BTreeSet<_> = header.paths.iter().map(String::as_str).collect();
    if paths.len() != header.paths.len() {
        return Err("Invalid Atom publication scopes".into());
    }
    for path in &paths {
        validate_path(path, true)?;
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
    crate::publication::init_epochs(conn)?;
    if conn.read_in_transaction("SELECT atom_epoch FROM ops.c115_rebuild_basis")?
        != vec![vec![json!(header.epoch)]]
    {
        return Err(Box::new(Stale("Atom publication basis has changed")));
    }
    if header.archive
        && (pending_paths.is_empty()
            || (header.operation == "capture_delta" && paths != pending_paths))
    {
        return Err(Box::new(Stale(SCOPE_CHANGED)));
    }
    if header.operation == "capture" {
        super::publish(
            conn,
            &header.model_pin.0,
            frames::read(stream),
            admitted.map_or(CaptureMode::Complete, CaptureMode::AdmittedComplete),
        )
        .map_err(|error| {
            if error.is::<InvalidCapture>() {
                Box::new(InvalidCapture("Atom refresh requires a complete capture")) as _
            } else {
                error
            }
        })?;
        super::full_receipts(conn, generation)?;
    } else if header.operation == "capture_delta" {
        apply(
            conn,
            generation,
            stream,
            &paths,
            pending_paths,
            header.archive,
            admitted,
        )?;
    } else {
        return Err("Unsupported Atom publication operation".into());
    }
    conn.exec("UPDATE ops.c115_rebuild_basis SET atom_epoch = atom_epoch + 1")?;
    header
        .epoch
        .checked_add(1)
        .ok_or_else(|| "Atom epoch overflow".into())
}

const PRIOR_CARRIERS: &str =
    "SELECT c.relative_path, c.sha256, c.observed_version, s.admitted, s.exact_ref,
            CASE WHEN s.admitted AND s.status_group = 'Current' THEN s.atom_id END,
            json_extract_string(s.parsed, '$.status') = 'ready', c.classified_template
     FROM src.atom_carriers c LEFT JOIN stg.atoms s USING (relative_path)";

fn read_prior_carriers(conn: &Connection) -> Result<BTreeMap<String, Vec<Value>>> {
    let mut prior = BTreeMap::new();
    conn.scan_in_transaction(PRIOR_CARRIERS, &[], |row| {
        let path = row[0]
            .as_str()
            .ok_or("Invalid committed carrier path")?
            .to_owned();
        prior.insert(path, row);
        Ok(())
    })?;
    Ok(prior)
}

#[cfg(test)]
mod prior_scan_tests {
    use super::*;
    use crate::database::Database;

    #[test]
    fn streams_prior_without_changing_public_read_limit() -> Result<()> {
        let database = Database::open(":memory:", "")?;
        let conn = database.connect()?;
        conn.exec("CREATE SCHEMA src")?;
        conn.exec("CREATE SCHEMA stg")?;
        conn.exec("CREATE TABLE src.atom_carriers(relative_path VARCHAR, sha256 VARCHAR, observed_version VARCHAR, classified_template VARCHAR)")?;
        conn.exec("CREATE TABLE stg.atoms(relative_path VARCHAR, admitted BOOLEAN, exact_ref VARCHAR, status_group VARCHAR, atom_id VARCHAR, parsed JSON)")?;
        conn.exec("INSERT INTO src.atom_carriers VALUES ('root/a.md', 'hash', 'version', NULL), ('root/b.md', NULL, NULL, 'template')")?;
        conn.exec("INSERT INTO stg.atoms VALUES ('root/a.md', true, 'ref', 'Current', 'P-S-1', '{\"status\":\"ready\"}')")?;
        let original = conn.read_in_transaction(PRIOR_CARRIERS)?;
        let expected: BTreeMap<_, _> = original
            .into_iter()
            .map(|row| (row[0].as_str().unwrap().to_owned(), row))
            .collect();
        assert_eq!(read_prior_carriers(&conn)?, expected);
        conn.exec("INSERT INTO src.atom_carriers SELECT 'large/' || lpad(i::VARCHAR, 6, '0') || repeat('y', 150), repeat('h', 64), 'v', 'class' FROM range(50000) t(i)")?;
        assert_eq!(
            conn.read_in_transaction(PRIOR_CARRIERS)
                .unwrap_err()
                .to_string(),
            "read result exceeds limit"
        );
        let actual = read_prior_carriers(&conn)?;
        assert_eq!(actual.len(), 50002);
        for (path, row) in expected {
            assert_eq!(actual.get(&path), Some(&row));
        }
        conn.begin()?;
        conn.exec("INSERT INTO src.atom_carriers VALUES ('root/staged.md', 'h', 'v', NULL)")?;
        assert!(read_prior_carriers(&conn)?.contains_key("root/staged.md"));
        conn.exec("ROLLBACK")?;
        assert!(!read_prior_carriers(&conn)?.contains_key("root/staged.md"));
        Ok(())
    }
}

fn apply(
    conn: &Connection,
    generation: &str,
    stream: impl std::io::BufRead,
    paths: &BTreeSet<&str>,
    pending_paths: BTreeSet<&str>,
    is_completion: bool,
    admitted: Option<&crate::typed_publication::Binding>,
) -> Result<()> {
    if paths.is_empty() || paths.contains(".") {
        return Err("Invalid Atom capture delta scopes".into());
    }
    if !is_completion
        && (pending_paths.iter().any(|pending| covered(pending, paths))
            || paths.iter().any(|path| covered(path, &pending_paths)))
    {
        return Err(Box::new(Stale(SCOPE_CHANGED)));
    }
    let delta = Delta::read(stream)?;
    let mut native = admitted
        .map(|binding| native::Native::load(conn, binding))
        .transpose()?
        .flatten();
    if is_completion
        && paths
            .iter()
            .any(|path| path.rsplit('/').next() != Some("09_archived"))
    {
        return Err("Invalid pending Archive directory".into());
    }
    if *paths != delta.scopes.iter().map(String::as_str).collect()
        || delta.addressed.iter().any(|path| {
            !covered(path, paths) || admitted.is_some_and(|binding| !binding.source_path(path))
        })
    {
        return Err("Capture delta differs from the requested scopes".into());
    }
    let prior = read_prior_carriers(conn)?;
    let manifest = conn.read_in_transaction(
        "SELECT relative_path, atom_id FROM stg.atoms WHERE admitted AND status_group = 'Current'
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
        .ok_or("Atom capture lacks the Manifest version witness")?;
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
            .chain(delta.classified.keys())
            .any(|name| !delta.addressed.contains(name))
        || delta.issues.len() != delta.errors.len()
        || delta.issues.iter().any(|issue| {
            issue
                .relative_path
                .as_ref()
                .is_none_or(|path| !delta.errors.contains_key(path))
                || !matches!(
                    issue.code.as_str(),
                    "read_error" | "parse_error" | "invalid_schema" | "invalid_value"
                )
        })
        || delta.removed.iter().any(|path| {
            delta.versions.contains_key(path)
                || delta.hashes.contains_key(path)
                || delta.classified.contains_key(path)
        })
    {
        return Err("Capture delta contains an unaddressed change".into());
    }

    if delta.addressed.contains(manifest_path) && !delta.reused.contains(manifest_path) {
        return Err("Project Manifest changed in standalone capture".into());
    }

    let dispositions = delta
        .candidates
        .keys()
        .chain(delta.errors.keys())
        .chain(&delta.removed)
        .chain(&delta.reused);
    let count = dispositions.clone().count();
    let disposed: BTreeSet<_> = dispositions.map(String::as_str).collect();
    if count != disposed.len()
        || disposed != delta.addressed.iter().map(String::as_str).collect()
        || prior
            .keys()
            .any(|path| covered(path, paths) && !disposed.contains(path.as_str()))
    {
        return Err("Atom delta has incomplete or conflicting carrier dispositions".into());
    }
    for path in &delta.reused {
        let row = prior
            .get(path.as_str())
            .ok_or("Reusable Atom carrier is unavailable")?;
        let matches =
            |record: Option<&Value>, prior: &Value| record.unwrap_or(&Value::Null) == prior;
        if !matches(delta.hashes.get(path), &row[1])
            || !matches(delta.versions.get(path), &row[2])
            || !matches(delta.classified.get(path), &row[7])
        {
            return Err("Reusable Atom carrier changed".into());
        }
    }
    let mut revisions = BTreeMap::<&str, Vec<&str>>::new();
    let mut current_slots = BTreeMap::<(&str, bool), Vec<&str>>::new();
    for (path, row) in &prior {
        let path = path.as_str();
        if row[3] != true
            || delta.removed.contains(path)
            || delta.candidates.contains_key(path)
            || delta.errors.contains_key(path)
        {
            continue;
        }
        if let Some(exact) = row[4].as_str() {
            revisions.entry(exact).or_default().push(path);
        }
        if let (Some(id), Some(ready)) = (row[5].as_str(), row[6].as_bool()) {
            current_slots.entry((id, ready)).or_default().push(path);
        }
    }
    for (path, pair) in &delta.candidates {
        let (atom, _) = carrier(pair)?;
        if let Some(binding) = admitted {
            binding.status_domains.check_atom(atom)?;
        }
        let exact = atom["_exact_ref"]
            .as_str()
            .ok_or("Invalid captured revision")?;
        if atom["source_path"] != path.as_str()
            || (atom["status_group"] == "Archived") != is_archive(path)
        {
            return Err("Atom delta requires matching Archive placement".into());
        }
        if prior
            .get(path.as_str())
            .is_some_and(|row| row[3] == true && row[4] != exact)
        {
            return Err("Atom delta cannot replace a different admission identity".into());
        }
        revisions.entry(exact).or_default().push(path);
        if atom["status_group"] == "Current" {
            let id = atom["id"].as_str().ok_or("Invalid Current Atom identity")?;
            current_slots
                .entry((id, atom["status"] == "ready"))
                .or_default()
                .push(path);
        }
    }
    let mut rejected = BTreeMap::<String, Vec<(&str, Vec<&str>)>>::new();
    for (code, groups) in [
        (
            "duplicate_revision",
            revisions.into_values().collect::<Vec<_>>(),
        ),
        ("duplicate_current", current_slots.into_values().collect()),
    ] {
        for mut group in groups.into_iter().filter(|group| group.len() > 1) {
            group.sort_unstable();
            for &path in &group {
                if path != manifest_path {
                    rejected
                        .entry(path.to_owned())
                        .or_default()
                        .push((code, group.clone()));
                }
            }
        }
    }
    // Addressed replacements can re-admit a previously rejected carrier.
    // The retained error survives until its carrier is addressed again.
    conn.exec(
        "DELETE FROM stg.atoms WHERE NOT admitted AND relative_path IN (
        SELECT relative_path FROM ops.ingestion_issues_atoms
        WHERE NOT attempted AND code IN ('duplicate_current', 'duplicate_revision')
    )",
    )?;
    for path in rejected.keys() {
        if prior.get(path.as_str()).is_some_and(|row| row[3] == true)
            && !delta.candidates.contains_key(path)
        {
            remove_carrier(conn, path, prefix, true, native.is_some())?;
        }
    }
    let replaced: Vec<_> = delta
        .candidates
        .keys()
        .chain(delta.errors.keys())
        .chain(&delta.removed)
        .cloned()
        .collect();
    for path in delta.removed.iter().chain(delta.errors.keys()).chain(
        delta
            .candidates
            .keys()
            .filter(|path| prior.get(path.as_str()).is_some_and(|row| row[3] != true)),
    ) {
        if prior.get(path.as_str()).is_some_and(|row| row[3] == true) {
            remove_carrier(conn, path, prefix, false, native.is_some())?;
        } else {
            conn.execute_write(
                "DELETE FROM src.atom_carriers WHERE relative_path = ?",
                &[json!(path)],
            )?;
        }
    }
    for (path, message) in &delta.errors {
        let diagnostic = message
            .as_str()
            .filter(|s| !s.is_empty())
            .ok_or("Invalid carrier diagnostic")?;
        let issue = delta
            .issues
            .iter()
            .find(|issue| issue.relative_path.as_ref() == Some(path) && issue.message == diagnostic)
            .ok_or("Rejected carrier has no matching ingestion issue")?;
        let hash = delta
            .hashes
            .get(path)
            .map(|value| {
                value
                    .as_str()
                    .filter(|hash| valid_digest(hash))
                    .ok_or("Invalid Atom digest")
            })
            .transpose()?;
        let template = delta
            .classified
            .get(path)
            .map(|v| v.as_str().ok_or("Invalid classified template"))
            .transpose()?;
        let version = delta.versions.get(path).or_else(|| {
            prior
                .get(path.as_str())
                .map(|row| &row[2])
                .filter(|v| !v.is_null())
        });
        stage_carrier(
            conn,
            path,
            hash,
            version,
            template,
            (issue.code == "read_error").then_some(diagnostic),
        )?;
    }
    for (path, pair) in &delta.candidates {
        if native.is_none()
            && !prior.get(path.as_str()).is_some_and(|row| row[3] == true)
            && !rejected.contains_key(path)
        {
            let (atom, _) = carrier(pair)?;
            projection::register_reference(
                conn,
                atom["ref"].as_str().ok_or("Invalid captured reference")?,
            )?;
        }
    }
    for (path, pair) in &delta.candidates {
        let (atom, edge) = carrier(pair)?;
        let hash = delta
            .hashes
            .get(path)
            .and_then(Value::as_str)
            .filter(|hash| valid_digest(hash))
            .ok_or("Atom candidate lacks a valid digest")?;
        let version = delta
            .versions
            .get(path)
            .ok_or("Atom candidate lacks a version witness")?;
        if atom["_source_sha256"] != hash || version[2] != atom["_source_bytes"] {
            return Err("Atom candidate digests differ".into());
        }
        if rejected.contains_key(path) {
            if prior.get(path.as_str()).is_some_and(|row| row[3] == true) {
                remove_carrier(conn, path, prefix, false, native.is_some())?;
            }
            stage_carrier(conn, path, Some(hash), Some(version), None, None)?;
            stage_atom(conn, path, atom, edge, false)?;
            continue;
        }
        if native.is_some() {
            remove_carrier(conn, path, prefix, false, true)?;
            stage_carrier(conn, path, Some(hash), Some(version), None, None)?;
            stage_atom(conn, path, atom, edge, true)?;
            continue;
        }
        match prior.get(path.as_str()).filter(|row| row[3] == true) {
            Some(row) if row[1] == hash => conn.execute_write(
                "UPDATE src.atom_carriers SET observed_version = ?::JSON::BIGINT[]
                 WHERE relative_path = ?",
                &[json!(version.to_string()), json!(path)],
            )?,
            Some(_) => projection::replace_summary(conn, path, atom, edge, version, hash, prefix)?,
            None => projection::add_atom(
                conn,
                path,
                atom,
                edge,
                version,
                hash,
                prefix,
                projection::Admission::Retained,
            )?,
        }
    }
    if let Some(native) = &mut native {
        if !replaced.is_empty()
            || admitted.is_some_and(|binding| {
                binding.profile == crate::typed_publication::Profile::DeclaredContentFixture
            })
        {
            native.refresh_staged(conn, prefix, paths)?;
        }
    } else if !replaced.is_empty() {
        conn.exec("DELETE FROM internal.native_frontier")?;
    }
    if !admitted.is_some_and(|b| b.profile == crate::typed_publication::Profile::Native) {
        evidence::refresh_duplicate_audit(conn)?;
    }
    let coverage = json!(paths);
    conn.execute_write(
        "DELETE FROM ops.ingestion_issues_atoms i WHERE i.attempted AND EXISTS (
            SELECT 1 FROM unnest(?::JSON::VARCHAR[]) t(p)
            WHERE i.relative_path = p OR starts_with(i.relative_path, p || '/')
         )",
        &[json!(coverage.to_string())],
    )?;
    conn.execute_write(
        "DELETE FROM ops.ingestion_issues_atoms WHERE NOT attempted
         AND list_contains(?::JSON::VARCHAR[], relative_path)",
        &[json!(serde_json::to_string(&replaced)?)],
    )?;
    let ordinal = conn.read_in_transaction(
        "SELECT coalesce(max(ordinal), -1) + 1 FROM ops.ingestion_issues_atoms WHERE NOT attempted",
    )?[0][0]
        .as_u64()
        .ok_or("Invalid ingestion issue ordinal")? as usize;
    for (offset, issue) in delta.issues.iter().enumerate() {
        issue.insert(conn, ordinal + offset)?;
    }
    for (path, issues) in rejected {
        for (code, related) in issues.into_iter().rev() {
            conn.execute_write(
                "INSERT INTO ops.ingestion_issues_atoms
                 SELECT (SELECT coalesce(max(ordinal), -1) + 1 FROM ops.ingestion_issues_atoms WHERE NOT attempted),
                        relative_path, ?, 'Duplicate native revision or Current identity',
                        exact_ref, ?::JSON::VARCHAR[], false, 'admission'
                 FROM stg.atoms WHERE relative_path = ?",
                &[json!(code), json!(serde_json::to_string(&related)?), json!(path)],
            )?;
        }
    }
    evidence::refresh_relation_intake(conn)?;
    conn.exec("DELETE FROM ops.runtime_diagnostics WHERE operation = 'atom_publication'")?;
    let mode = if is_completion {
        "archive"
    } else {
        "incremental"
    };
    let deferred = if is_completion {
        BTreeSet::new()
    } else {
        pending_paths
    };
    let foreground: Vec<_> = paths
        .iter()
        .copied()
        .filter(|path| !is_completion && !is_archive(path))
        .collect();
    let archive: Vec<_> = paths
        .iter()
        .copied()
        .filter(|path| {
            is_completion
                || is_archive(path)
                || prior
                    .keys()
                    .map(String::as_str)
                    .chain(replaced.iter().map(String::as_str))
                    .any(|carrier| is_archive(carrier) && within(carrier, path))
        })
        .collect();
    super::evidence::publish_generations(
        conn,
        generation,
        mode,
        coverage,
        json!(deferred),
        &foreground,
        &archive,
    )?;
    Ok(())
}

fn remove_carrier(
    conn: &Connection,
    path: &str,
    prefix: &str,
    retain_rejected: bool,
    native: bool,
) -> Result<()> {
    if !native {
        return projection::remove_atom(conn, path, prefix, retain_rejected);
    }
    if retain_rejected {
        return conn.execute_write(
            "UPDATE stg.atoms SET admitted=false WHERE relative_path=?",
            &[json!(path)],
        );
    }
    conn.execute_write(
        "DELETE FROM stg.atoms WHERE relative_path=?",
        &[json!(path)],
    )?;
    conn.execute_write(
        "DELETE FROM src.atom_carriers WHERE relative_path=?",
        &[json!(path)],
    )
}

impl Delta {
    fn read(stream: impl std::io::BufRead) -> Result<Self> {
        let mut frames = frames::read(stream);
        let mut delta = Self::default();
        for frame in frames.by_ref() {
            let frame: Value = serde_json::from_slice(&frame?)?;
            if frame.is_null() {
                if frames.next().is_none() {
                    return Ok(delta);
                }
                return Err("Trailing capture delta frames".into());
            }
            let [field, value] = frame
                .as_array()
                .ok_or("Invalid capture delta frame")?
                .as_slice()
            else {
                return Err("Invalid capture delta frame".into());
            };
            match field.as_str() {
                Some("discovery_error")
                    if delta.addressed.is_empty() && delta.scopes.is_empty() =>
                {
                    return Err(discovery_error(value, frames)?);
                }
                Some("scopes" | "addressed" | "removed" | "reused") => {
                    let path = value.as_str().ok_or("Invalid capture delta path")?;
                    validate_path(path, false)?;
                    let items = match field.as_str() {
                        Some("scopes") => &mut delta.scopes,
                        Some("addressed") => &mut delta.addressed,
                        Some("removed") => &mut delta.removed,
                        _ => &mut delta.reused,
                    };
                    if !items.insert(path.to_owned()) {
                        return Err("Duplicate capture delta path".into());
                    }
                }
                Some("issues") => delta.issues.push(serde_json::from_value(value.clone())?),
                Some("candidates" | "versions" | "hashes" | "errors" | "classified") => {
                    let pair = if let Some(tuple) = value.as_array() {
                        tuple.as_slice()
                    } else {
                        tagged_tuple(value)?
                    };
                    let [path, record] = pair else {
                        return Err("Invalid capture delta index".into());
                    };
                    let path = path.as_str().ok_or("Invalid capture delta carrier path")?;
                    validate_path(path, false)?;
                    match field.as_str() {
                        Some("candidates") => insert(&mut delta.candidates, path, record.clone())?,
                        Some("versions") => {
                            insert(&mut delta.versions, path, parse_version(record)?)?
                        }
                        Some("errors") => insert(&mut delta.errors, path, record.clone())?,
                        Some("classified") => insert(&mut delta.classified, path, record.clone())?,
                        _ => insert(&mut delta.hashes, path, record.clone())?,
                    }
                }
                _ => return Err("Atom delta only supports admitted carrier changes".into()),
            }
        }
        Err("Incomplete capture delta".into())
    }
}

fn tagged_tuple(value: &Value) -> Result<&[Value]> {
    value["@"][1]
        .as_array()
        .filter(|_| value["@"][0] == "tuple" && value.as_object().is_some_and(|v| v.len() == 1))
        .map(Vec::as_slice)
        .ok_or_else(|| "Invalid capture tuple".into())
}

fn carrier(value: &Value) -> Result<(&Value, &Value)> {
    match tagged_tuple(value)? {
        [atom, containment] => Ok((atom, containment)),
        _ => Err("Invalid Atom candidate".into()),
    }
}

pub(super) fn covered(path: &str, scopes: &BTreeSet<&str>) -> bool {
    scopes.iter().any(|scope| within(path, scope))
}

fn within(path: &str, scope: &str) -> bool {
    path == scope
        || path
            .strip_prefix(scope)
            .is_some_and(|suffix| suffix.starts_with('/'))
}
