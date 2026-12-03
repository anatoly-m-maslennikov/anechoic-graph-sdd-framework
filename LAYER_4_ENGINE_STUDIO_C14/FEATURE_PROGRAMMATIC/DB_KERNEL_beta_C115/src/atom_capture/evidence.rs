use super::*;
use serde::Deserialize;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Issue {
    pub relative_path: Option<String>,
    pub code: String,
    pub message: String,
    atom_ref: Option<String>,
    related_paths: Vec<String>,
}

pub(super) fn stage_carrier(
    conn: &Connection,
    path: &str,
    hash: Option<&str>,
    version: Option<&Value>,
    template: Option<&str>,
    read_error: Option<&str>,
) -> Result<()> {
    conn.execute_write(
        "INSERT INTO src.atom_carriers VALUES (?, ?, ?::JSON::BIGINT[], ?, ?)",
        &[
            json!(path),
            json!(hash),
            json!(version.map(Value::to_string)),
            json!(template),
            json!(read_error),
        ],
    )
}

pub(super) fn stage_atom(
    conn: &Connection,
    path: &str,
    atom: &Value,
    edge: &Value,
    admitted: bool,
) -> Result<()> {
    let mut parsed = atom.clone();
    let body = parsed
        .as_object_mut()
        .ok_or("Invalid Atom record")?
        .remove("_content_bytes")
        .ok_or("Missing Atom body")?;
    let tagged = body["@"][1]
        .as_str()
        .filter(|_| body["@"][0] == "bytes")
        .ok_or("Invalid Atom body")?;
    let id = atom["id"].as_str().ok_or("Invalid Atom identity")?;
    let exact = atom["_exact_ref"].as_str().ok_or("Invalid Atom revision")?;
    let group = atom["status_group"]
        .as_str()
        .ok_or("Invalid Atom status group")?;
    if !matches!(group, "Current" | "Draft" | "Archived" | "Backlog")
        || atom["source_path"] != path
        || edge["source_ref"] != atom["ref"]
        || edge["source_kind"] != "Atom"
    {
        return Err("Invalid staged Atom record".into());
    }
    // Decode at admission so a subsequent promotion cannot encounter a malformed body.
    conn.read_params_in_transaction("SELECT decode(from_base64(?))", &[json!(tagged)])?;
    conn.execute_write(
        "INSERT INTO stg.atoms VALUES (?, ?, ?, ?, ?::JSON, from_base64(?), ?::JSON, ?)",
        &[
            json!(path),
            json!(id),
            json!(exact),
            json!(group),
            json!(parsed.to_string()),
            json!(tagged),
            json!(edge.to_string()),
            json!(admitted),
        ],
    )
}

pub(super) fn duplicates<'a>(
    records: &'a BTreeMap<String, Value>,
    atoms: &BTreeMap<String, Value>,
    errors: &BTreeMap<String, Value>,
    issues: &[Issue],
) -> Result<BTreeMap<&'a str, (&'a Value, &'a Value)>> {
    let mut parsed = BTreeMap::new();
    for (path, value) in records {
        let tuple = value["@"][1]
            .as_array()
            .filter(|_| value["@"][0] == "tuple")
            .ok_or("Invalid rejected duplicate tuple")?;
        let [atom, edge] = tuple.as_slice() else {
            return Err("Invalid rejected duplicate tuple".into());
        };
        if atom["source_path"] != path.as_str()
            || atoms.contains_key(path)
            || !errors.contains_key(path)
            || !issues.iter().any(|i| {
                i.relative_path.as_deref() == Some(path)
                    && matches!(i.code.as_str(), "duplicate_revision" | "duplicate_current")
            })
        {
            return Err("Rejected duplicate lacks matching admission evidence".into());
        }
        parsed.insert(path.as_str(), (atom, edge));
    }
    for (&path, (record, _)) in &parsed {
        if !parsed
            .iter()
            .map(|(&path, (atom, _))| (path, *atom))
            .chain(atoms.iter().map(|(path, atom)| (path.as_str(), atom)))
            .any(|(other, atom)| {
                other != path
                    && (atom["_exact_ref"] == record["_exact_ref"]
                        || (atom["status_group"] == "Current"
                            && record["status_group"] == "Current"
                            && atom["id"] == record["id"]
                            && (atom["status"] == "ready") == (record["status"] == "ready")))
            })
        {
            return Err("Rejected duplicate has no conflicting carrier".into());
        }
    }
    Ok(parsed)
}

pub(super) fn publish_issues(conn: &Connection, issues: &[Issue], foreground: bool) -> Result<()> {
    conn.exec(if foreground {
        "DELETE FROM ops.ingestion_issues_atoms WHERE NOT attempted OR NOT
          coalesce(list_contains(string_split(relative_path, '/'), '09_archived'), false)"
    } else {
        "DELETE FROM ops.ingestion_issues_atoms"
    })?;
    for (ordinal, issue) in issues.iter().enumerate() {
        issue.insert(conn, ordinal)?;
    }
    refresh_relation_intake(conn)
}

pub(super) fn refresh_relation_intake(conn: &Connection) -> Result<()> {
    conn.exec(
        "DELETE FROM ops.ingestion_issues_atoms WHERE NOT attempted AND code='undeclared_relation';
         INSERT INTO ops.ingestion_issues_atoms
         SELECT (SELECT coalesce(max(ordinal), -1) FROM ops.ingestion_issues_atoms)
                    + row_number() OVER (ORDER BY relative_path, filename, observed),
                CASE WHEN relative_path = '.' THEN filename ELSE relative_path || '/' || filename END,
                issue_category, diagnostic, reference, []::VARCHAR[], false, 'validation'
         FROM main.atom_schema_issues WHERE issue_category = 'undeclared_relation'",
    )
}

impl Issue {
    pub(super) fn insert(&self, conn: &Connection, ordinal: usize) -> Result<()> {
        if let Some(path) = &self.relative_path {
            validate_path(path, false)?;
        }
        for path in &self.related_paths {
            validate_path(path, false)?;
        }
        if self.code.is_empty() || self.message.is_empty() {
            return Err("Invalid Atom ingestion issue".into());
        }
        let stage = match self.code.as_str() {
            "discovery_error" => "discovery",
            "read_error" => "read",
            "parse_error" => "parse",
            "duplicate_revision" | "duplicate_current" => "admission",
            _ => "validation",
        };
        conn.execute_write(
            "INSERT INTO ops.ingestion_issues_atoms VALUES
             (?, ?, ?, ?, ?, ?::JSON::VARCHAR[], false, ?)",
            &[
                json!(ordinal),
                json!(self.relative_path),
                json!(self.code),
                json!(self.message),
                json!(self.atom_ref),
                json!(serde_json::to_string(&self.related_paths)?),
                json!(stage),
            ],
        )
    }
}

pub(crate) fn revision_role(conn: &Connection) -> Result<&'static str> {
    let has_role = !conn
        .read_in_transaction(
            "SELECT 1 FROM information_schema.tables WHERE table_catalog=current_database()
         AND table_schema='mrt' AND table_name='issues_atoms' AND table_type='BASE TABLE'",
        )?
        .is_empty();
    Ok(if has_role {
        "mrt.issues_atoms"
    } else {
        "main.atom_duplicate_revision_issues"
    })
}

pub(crate) fn admit_revision_role(conn: &Connection) -> Result<()> {
    if revision_role(conn)? == "mrt.issues_atoms" {
        return Ok(());
    }
    conn.exec(
        "CREATE TABLE mrt.issues_atoms AS SELECT * FROM main.atom_duplicate_revision_issues;
         DROP TABLE main.atom_duplicate_revision_issues;
         CREATE VIEW main.atom_duplicate_revision_issues AS SELECT * FROM mrt.issues_atoms",
    )
}

pub(super) fn refresh_duplicate_audit(conn: &Connection) -> Result<()> {
    let role = revision_role(conn)?;
    conn.exec(&format!(
        "DELETE FROM {role} WHERE issue_category = 'duplicate_atom_revision'"
    ))?;
    conn.exec(&format!(
        "INSERT INTO {role}
         WITH revisions AS (
          SELECT a.relative_path, a.filename, a.reference,
                 regexp_replace(r.exact_ref, '@[1-9][0-9]*(-draft)?$', '') AS atom_id,
                 regexp_extract(r.exact_ref, '@([1-9][0-9]*)(-draft)?$', 1) AS version
          FROM main.atoms a JOIN internal.native_exact_refs r USING (reference)
          WHERE a.status_group IN ('Current', 'Archived')
         ), collisions AS (
          SELECT atom_id, version FROM revisions
          WHERE regexp_full_match(atom_id, '.+-[A-Z]-[0-9]+') AND try_cast(version AS BIGINT) > 0
          GROUP BY atom_id, version HAVING count(*) > 1
         )
         SELECT reference, relative_path, filename,
                'duplicate_atom_revision', 'atom_id,version', atom_id, version,
                'Multiple Atom files share this Atom ID and Version.'
         FROM revisions JOIN collisions USING (atom_id, version)",
    ))
}

pub(super) fn publish_generations(
    conn: &Connection,
    generation: &str,
    mode: &str,
    coverage: Value,
    deferred: Value,
    foreground: &[&str],
    archive: &[&str],
) -> Result<()> {
    conn.execute_write(
        "UPDATE ops.source_generations SET generation = ?::UUID, capture_mode = ?,
           coverage = ?::JSON::VARCHAR[], deferred = ?::JSON::VARCHAR[],
           carrier_count = (SELECT count(*) FROM src.atom_carriers),
           parsed_count = (SELECT count(*) FROM stg.atoms),
           issue_count = (SELECT count(*) FROM ops.ingestion_issues_atoms WHERE NOT attempted)
           WHERE scope = 'atoms'",
        &[
            json!(generation),
            json!(mode),
            json!(coverage.to_string()),
            json!(deferred.to_string()),
        ],
    )?;
    for (scope, paths, scoped_deferred) in [
        ("atoms_foreground", foreground, deferred),
        ("atoms_archive", archive, json!([])),
    ] {
        if paths.is_empty() {
            continue;
        }
        conn.execute_write(
            "INSERT OR REPLACE INTO ops.source_generations
             WITH receipt AS (
               SELECT ? AS scope, ?::JSON::VARCHAR[] AS coverage, ?::JSON::VARCHAR[] AS deferred
             )
             SELECT r.scope, g.generation, g.manifest_sha256, g.model_sha256, g.capture_mode,
               (SELECT count(*) FROM src.atom_carriers WHERE
                 list_contains(string_split(relative_path, '/'), '09_archived') = (r.scope = 'atoms_archive')),
               (SELECT count(*) FROM stg.atoms WHERE
                 list_contains(string_split(relative_path, '/'), '09_archived') = (r.scope = 'atoms_archive')),
               (SELECT count(*) FROM ops.ingestion_issues_atoms WHERE NOT attempted AND
                 list_contains(string_split(relative_path, '/'), '09_archived') = (r.scope = 'atoms_archive')),
               r.coverage, r.deferred
             FROM ops.source_generations g CROSS JOIN receipt r WHERE g.scope = 'atoms'",
            &[json!(scope), json!(serde_json::to_string(paths)?), json!(scoped_deferred.to_string())],
        )?;
    }
    Ok(())
}
