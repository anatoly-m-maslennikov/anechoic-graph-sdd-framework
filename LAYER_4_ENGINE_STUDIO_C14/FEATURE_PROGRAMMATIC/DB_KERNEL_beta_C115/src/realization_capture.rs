use crate::database::{Connection, Result};
use serde::Deserialize;
use serde_json::{Map, Value, json};
use std::collections::{BTreeMap, BTreeSet};

#[derive(Deserialize)]
pub struct Capture {
    mode: String,
    coverage: Coverage,
    actions: Actions,
    failures: Vec<Failure>,
    bindings: BTreeMap<String, Binding>,
    sources: BTreeMap<String, CapturedSource>,
    hashes_complete: bool,
}

#[derive(Deserialize)]
struct Coverage {
    complete: Vec<String>,
    incomplete: Vec<String>,
}

#[derive(Deserialize)]
struct Actions {
    replaced: Vec<String>,
    reused: Vec<String>,
    removed: Vec<String>,
}

#[derive(Deserialize)]
struct CapturedSource {
    sha256: Option<String>,
    source: Source,
}

#[derive(Clone, Deserialize, PartialEq)]
pub struct Source {
    language: String,
    status: String,
    signature: String,
    error_message: Option<String>,
    imports: Vec<Value>,
    forwarded: Vec<Value>,
    named_uses: Vec<Value>,
}

#[derive(Debug, Deserialize)]
struct Failure {
    path: String,
    stage: String,
    code: String,
    diagnostic: String,
}

#[derive(Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct CaptureFailure {
    error: String,
    capture: Option<FailureEvidence>,
}

#[derive(Debug, Deserialize)]
struct FailureEvidence {
    failures: Vec<Failure>,
}

impl std::fmt::Display for CaptureFailure {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        formatter.write_str(&self.error)
    }
}

impl std::error::Error for CaptureFailure {}

impl CaptureFailure {
    pub fn record(&self, conn: &Connection) -> Result<()> {
        if let Some(evidence) = &self.capture {
            conn.transaction(|| {
                for failure in &evidence.failures {
                    failure.record(conn, true)?;
                }
                Ok(())
            })?;
        }
        Ok(())
    }
}

impl Failure {
    fn record(&self, conn: &Connection, attempted: bool) -> Result<()> {
        validate_path(&self.path, true)?;
        if self.stage.is_empty() || self.code.is_empty() || self.diagnostic.is_empty() {
            return Err("Invalid Realization diagnostic".into());
        }
        conn.execute_write(
            "INSERT OR IGNORE INTO ops.ingestion_issues_realization VALUES (?, ?, ?, ?, ?)",
            &[
                json!(self.path),
                json!(self.stage),
                json!(self.code),
                json!(self.diagnostic),
                json!(attempted),
            ],
        )
    }
}

#[derive(Deserialize)]
struct Binding {
    owner: String,
    signature: String,
    sha256: Option<String>,
    status: String,
    pins: Vec<Value>,
}

pub(crate) fn source_basis(conn: &Connection) -> Result<Vec<Vec<Value>>> {
    conn.read_in_transaction(
        "SELECT c.relative_path, c.sha256, to_json(struct_pack(
               language := f.language, status := f.status, signature := c.signature,
               error_message := f.error_message, imports := f.imports,
               forwarded := f.forwarded, named_uses := f.named_uses))::VARCHAR
             FROM src.realization_sources c JOIN stg.realization_files f USING (relative_path)",
    )
}

impl Capture {
    pub(crate) fn check_rebuild_coverage(&self) -> Result<()> {
        if self.mode != "full" || !self.coverage.complete.iter().any(|path| path == ".") {
            return Err("Graph rebuild requires complete Project capture scope".into());
        }
        Ok(())
    }

    pub fn has_source(&self, path: &str) -> bool {
        self.sources.contains_key(path)
    }

    pub fn publish(
        &self,
        conn: &Connection,
        generation: &str,
        instance: &str,
        changed: &BTreeMap<String, Source>,
        removed: &[String],
    ) -> Result<()> {
        let prior = source_basis(conn)?;
        let previous: BTreeMap<_, _> = prior
            .iter()
            .map(|row| {
                let path = row[0]
                    .as_str()
                    .ok_or("invalid committed Realization path")?;
                let source: Source =
                    serde_json::from_str(row[2].as_str().ok_or("invalid committed source")?)?;
                Ok((path, (row[1].as_str(), source)))
            })
            .collect::<Result<_>>()?;
        let complete = path_set(&self.coverage.complete, true)?;
        let incomplete = path_set(&self.coverage.incomplete, true)?;
        let replaced = path_set(&self.actions.replaced, false)?;
        let reused = path_set(&self.actions.reused, false)?;
        let removed_actions = path_set(&self.actions.removed, false)?;
        let removed_projection = path_set(removed, false)?;
        let absent: BTreeSet<_> = previous
            .keys()
            .copied()
            .filter(|path| !self.sources.contains_key(*path))
            .collect();

        if !matches!(self.mode.as_str(), "full" | "addressed")
            || !replaced.is_disjoint(&reused)
            || !removed_actions.is_disjoint(&replaced)
            || !removed_actions.is_disjoint(&reused)
            || !removed_actions.is_subset(&absent)
            || removed_projection != absent
            || replaced
                .iter()
                .chain(&reused)
                .any(|path| !self.sources.contains_key(*path))
            || self.hashes_complete != self.sources.values().all(|source| source.sha256.is_some())
        {
            return Err("Realization capture actions or digest completeness disagree".into());
        }

        let covered = |path: &str| {
            complete.iter().any(|scope| within(path, scope))
                && !incomplete.iter().any(|scope| within(path, scope))
        };
        if absent
            .iter()
            .any(|path| !removed_actions.contains(path) && !covered(path))
        {
            return Err("Realization capture cannot establish source absence".into());
        }
        let mut writes = Vec::new();
        let mut source_changes = BTreeSet::new();
        for (path, entry) in &self.sources {
            validate_path(path, false)?;
            validate_digest(entry.sha256.as_deref())?;
            let source = entry.source.normalized()?;
            let prior = previous.get(path.as_str());
            if prior.is_none_or(|(_, old)| old != &source) {
                source_changes.insert(path.as_str());
                let incoming = changed
                    .get(path)
                    .ok_or("Missing changed Realization source")?;
                if incoming.normalized()? != source {
                    return Err("Graph change and captured source differ".into());
                }
            }
            if prior != Some(&(entry.sha256.as_deref(), source.clone())) {
                writes.push((path, &entry.sha256, source));
            }
        }
        if changed.keys().map(String::as_str).collect::<BTreeSet<_>>() != source_changes {
            return Err("Graph change includes an unchanged source".into());
        }
        for path in absent
            .iter()
            .copied()
            .chain(writes.iter().map(|(path, _, _)| path.as_str()))
        {
            for (table, column) in [
                ("src.realization_sources", "relative_path"),
                ("stg.realization_files", "relative_path"),
                ("_anechoic_import_cache.sources", "path"),
                ("_anechoic_import_cache.sites", "path"),
            ] {
                conn.execute_write(
                    &format!("DELETE FROM {table} WHERE {column} = ?"),
                    &[json!(path)],
                )?;
            }
        }
        for (path, digest, source) in writes {
            source.write(conn, path, digest)?;
        }
        // Clear only issues from authoritative coverage or explicit removals.
        conn.execute_write(
            "DELETE FROM ops.ingestion_issues_realization issue WHERE
             (EXISTS (SELECT 1 FROM unnest(?::JSON::VARCHAR[]) t(p)
                  WHERE p = '.' OR issue.relative_path = p OR starts_with(issue.relative_path, p || '/'))
              AND NOT EXISTS (SELECT 1 FROM unnest(?::JSON::VARCHAR[]) t(p)
                  WHERE p = '.' OR issue.relative_path = p OR starts_with(issue.relative_path, p || '/')))
             OR list_contains(?::JSON::VARCHAR[], issue.relative_path)",
            &[
                array(&self.coverage.complete)?, array(&self.coverage.incomplete)?, array(&self.actions.removed)?,
            ],
        )?;
        for failure in &self.failures {
            failure.record(conn, false)?;
        }
        conn.exec("DELETE FROM main.import_read_issues")?;
        conn.exec(
            "INSERT INTO main.import_read_issues
             SELECT relative_path, error_message FROM stg.realization_files
             WHERE status = 'read_error' AND error_message IS NOT NULL",
        )?;
        conn.execute_write(
            "UPDATE ops.realization_source_generation SET generation = ?::UUID, instance_id = ?,
              capture_mode = ?, complete = ?::JSON::VARCHAR[], incomplete = ?::JSON::VARCHAR[],
              replaced = ?::JSON::VARCHAR[], reused = ?::JSON::VARCHAR[], removed = ?::JSON::VARCHAR[],
              source_count = ?, hashes_complete = ?, issue_count = (
                  SELECT count(*) FROM ops.ingestion_issues_realization WHERE NOT attempted
              ), observed_at = current_timestamp WHERE scope = 'realization'",
            &[
                json!(generation), json!(instance), json!(self.mode),
                array(&self.coverage.complete)?, array(&self.coverage.incomplete)?,
                array(&self.actions.replaced)?, array(&self.actions.reused)?, array(&self.actions.removed)?,
                json!(self.sources.len()), json!(self.hashes_complete),
            ],
        )?;
        self.write_bindings(conn, generation, instance)
    }

    fn write_bindings(&self, conn: &Connection, generation: &str, instance: &str) -> Result<()> {
        conn.exec("DELETE FROM stg.realization_bindings")?;
        for (path, binding) in &self.bindings {
            validate_path(path, false)?;
            validate_path(&binding.owner, true)?;
            validate_digest(binding.sha256.as_deref())?;
            if !matches!(binding.status.as_str(), "valid" | "empty" | "invalid")
                || binding.signature.is_empty()
            {
                return Err("Invalid Realization binding evidence".into());
            }
            let pins = named(&binding.pins, &["section", "atom_id", "version"])?;
            conn.execute_write(
                "INSERT INTO stg.realization_bindings VALUES (?, ?, ?, ?, ?,
                  ?::JSON::STRUCT(section VARCHAR, atom_id VARCHAR, version INTEGER)[])",
                &[
                    json!(path),
                    json!(binding.owner),
                    json!(binding.signature),
                    json!(binding.sha256),
                    json!(binding.status),
                    array(&pins)?,
                ],
            )?;
        }
        conn.execute_write(
            "UPDATE ops.realization_binding_generation SET generation = ?::UUID, instance_id = ?,
              coverage = ['.'], binding_count = ?, hashes_complete = ? WHERE scope = 'realization_bindings'",
            &[
                json!(generation), json!(instance), json!(self.bindings.len()),
                json!(self.bindings.values().all(|binding| binding.sha256.is_some())),
            ],
        )
    }
}

impl Source {
    fn normalized(&self) -> Result<Self> {
        let mut source = self.clone();
        source.forwarded = named(&self.forwarded, &["source", "name", "line", "column"])?;
        source.named_uses = named(&self.named_uses, &["name", "line", "column"])?;
        Ok(source)
    }

    fn write(&self, conn: &Connection, path: &str, digest: &Option<String>) -> Result<()> {
        conn.execute_write(
            "INSERT INTO src.realization_sources VALUES (?, ?, ?)",
            &[json!(path), json!(digest), json!(self.signature)],
        )?;
        conn.execute_write(
            "INSERT INTO stg.realization_files VALUES (?, ?, ?, ?, ?::JSON::STRUCT(
             module VARCHAR, name VARCHAR, level INTEGER, line INTEGER, \"column\" INTEGER,
             type_only BOOLEAN, previous_image BOOLEAN)[], ?::JSON::STRUCT(
             source VARCHAR, name VARCHAR, line INTEGER, \"column\" INTEGER)[], ?::JSON::STRUCT(
             name VARCHAR, line INTEGER, \"column\" INTEGER)[])",
            &[
                json!(path),
                json!(self.language),
                json!(self.status),
                json!(self.error_message),
                array(&self.imports)?,
                array(&self.forwarded)?,
                array(&self.named_uses)?,
            ],
        )?;
        conn.execute_write(
            "INSERT INTO _anechoic_import_cache.sources VALUES (?, ?, ?, ?, ?)",
            &[
                json!(path),
                json!(self.language),
                json!(self.status),
                json!(self.signature),
                json!(self.error_message),
            ],
        )?;
        for (ordinal, site) in self.imports.iter().enumerate() {
            conn.execute_write(
                "INSERT INTO _anechoic_import_cache.sites VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                &[
                    json!(path),
                    json!(ordinal),
                    site["module"].clone(),
                    site["name"].clone(),
                    site["level"].clone(),
                    site["line"].clone(),
                    site["column"].clone(),
                    site["type_only"].clone(),
                    site["previous_image"].clone(),
                ],
            )?;
        }
        Ok(())
    }
}

fn array(values: &[impl serde::Serialize]) -> Result<Value> {
    Ok(json!(serde_json::to_string(values)?))
}

fn named(rows: &[Value], fields: &[&str]) -> Result<Vec<Value>> {
    rows.iter()
        .map(|row| match row {
            Value::Array(row) if row.len() == fields.len() => Ok(Value::Object(
                fields
                    .iter()
                    .zip(row)
                    .map(|(&key, value)| (key.to_owned(), value.clone()))
                    .collect::<Map<_, _>>(),
            )),
            Value::Object(row)
                if row.len() == fields.len()
                    && fields.iter().all(|field| row.contains_key(*field)) =>
            {
                Ok(Value::Object(row.clone()))
            }
            _ => Err("Invalid structured Realization row".into()),
        })
        .collect()
}

fn path_set(paths: &[String], prefix: bool) -> Result<BTreeSet<&str>> {
    let mut unique = BTreeSet::new();
    for path in paths {
        validate_path(path, prefix)?;
        if !unique.insert(path.as_str()) {
            return Err("Duplicate Realization path".into());
        }
    }
    Ok(unique)
}

fn validate_path(path: &str, prefix: bool) -> Result<()> {
    if prefix && path == "." {
        return Ok(());
    }
    if path.contains(['\\', '\0']) || path.split('/').any(|part| matches!(part, "" | "." | "..")) {
        return Err("Invalid Project-relative Realization path".into());
    }
    Ok(())
}

fn validate_digest(digest: Option<&str>) -> Result<()> {
    if digest.is_some_and(|hash| {
        hash.len() != 64
            || !hash
                .bytes()
                .all(|c| c.is_ascii_hexdigit() && !c.is_ascii_uppercase())
    }) {
        return Err("Invalid Realization digest".into());
    }
    Ok(())
}

fn within(path: &str, prefix: &str) -> bool {
    prefix == "."
        || path == prefix
        || path
            .strip_prefix(prefix)
            .is_some_and(|suffix| suffix.starts_with('/'))
}
