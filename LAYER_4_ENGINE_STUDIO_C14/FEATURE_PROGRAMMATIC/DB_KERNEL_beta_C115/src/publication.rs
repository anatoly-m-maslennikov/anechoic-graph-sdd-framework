use crate::{
    State, atom_capture,
    database::{Connection, Result},
    results,
};
use serde::Deserialize;
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};
use uuid::Uuid;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Request {
    generation: String,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Submission {
    instance_id: String,
    model_pin: (String, String, String),
    atom_epoch: u64,
    graph_epoch: u64,
    target: String,
    selection: Value,
    has_graph: bool,
    has_capture: bool,
}

#[derive(Deserialize)]
struct GraphFrame {
    result: Graph,
}

type SqlRows = Vec<Vec<Value>>;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Graph {
    capture: Capture,
    changed: BTreeMap<String, Source>,
    removed: Vec<String>,
    facts: (SqlRows, SqlRows, SqlRows, Vec<[String; 2]>, Vec<String>),
    boundaries: (SqlRows, SqlRows, SqlRows),
    call_sites: SqlRows,
    trace: (Vec<Value>, BTreeMap<String, String>),
    measurements: BTreeMap<String, [u32; 6]>,
}

#[derive(Deserialize)]
struct Capture {
    mode: String,
    coverage: Coverage,
    actions: Actions,
    failures: Vec<Value>,
    bindings: BTreeMap<String, Value>,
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
    #[serde(default)]
    moved: Vec<Value>,
    removed: Vec<String>,
}

#[derive(Deserialize)]
struct CapturedSource {
    sha256: String,
    source: Source,
}

#[derive(Deserialize, PartialEq)]
struct Source {
    language: String,
    status: String,
    signature: String,
    error_message: Option<String>,
    imports: Vec<Value>,
    forwarded: Vec<Value>,
    named_uses: Vec<Value>,
}

const STALE: &str = "Rebuild publication basis has changed";

fn receipt(status: u16, code: &str, message: &str) -> (u16, Value) {
    (status, json!({"error":{"code":code,"message":message}}))
}

pub fn rebuild(state: &State, body: &[u8]) -> (u16, Value) {
    let Ok(request) = serde_json::from_slice::<Request>(body) else {
        return receipt(400, "value_error", "Invalid publication upload reference");
    };
    let unavailable = || receipt(503, "workbench_unavailable", "Workbench unavailable");
    let Ok(_publication) = state.publication.write() else {
        return unavailable();
    };
    let Ok(conn) = state.writer.lock() else {
        return unavailable();
    };
    let Ok(generation) = Uuid::parse_str(&request.generation) else {
        return receipt(400, "value_error", "Invalid publication generation");
    };
    let generation = generation.hyphenated().to_string();
    if conn.begin().is_err() {
        return unavailable();
    }
    let staged = (|| {
        let target = publish(&conn, &generation, &state.instance)?;
        let scope = match target.strip_prefix("main.").unwrap_or(&target) {
            "all" | "workbench_results" => results::Refresh::All,
            target if atom_target(target) => results::Refresh::Atoms,
            target => {
                results::selector(target).map_or(results::Refresh::Graph, results::Refresh::One)
            }
        };
        let refresh = results::stage_refresh(state, &conn, scope)?;
        Ok((target, refresh))
    })();
    #[cfg(test)]
    if staged.is_ok()
        && let Some((entered, release)) = state.pause.lock().unwrap().take()
    {
        entered.send(()).unwrap();
        release.recv().unwrap();
    }
    // Page resolves the Result and reads its table under this same lock.
    let Ok(mut registry) = state.results.lock() else {
        let _ = conn.finish::<()>(Err("Result registry unavailable".into()));
        return unavailable();
    };
    match conn.finish(staged) {
        Ok((target, staged)) => {
            let mut ids = BTreeMap::new();
            for (old, new, result) in staged {
                registry.remove(&old);
                if result.visible(state.result_ttl) {
                    ids.insert(old, new.clone());
                }
                registry.insert(new, result);
            }
            (
                200,
                json!({"result":{"status":"ready","target":target,"result_ids":ids}}),
            )
        }
        Err(err) if err.to_string() == STALE => receipt(409, "stale_projection_basis", STALE),
        Err(err) => {
            eprintln!("C115 rebuild rolled back: {err}");
            receipt(400, "query_error", "Rebuild publication failed")
        }
    }
}

fn upload(conn: &Connection, generation: &str) -> Result<(Submission, Vec<u8>)> {
    // generation is rendered from a parsed UUID.
    let records = conn.read_in_transaction(&format!(
        "SELECT part_count, CASE WHEN length(submission) <= 16384 THEN submission END
         FROM ops.capture_uploads WHERE generation = '{generation}'::UUID"
    ))?;
    let [record] = records.as_slice() else {
        return Err("Capture upload is unavailable".into());
    };
    let count = record[0]
        .as_u64()
        .filter(|n| *n <= 32)
        .ok_or("Invalid capture part count")?;
    let header: Submission = serde_json::from_str(record[1].as_str().ok_or("Invalid submission")?)?;
    let parts = conn.read_in_transaction(&format!(
        "SELECT ordinal, CASE WHEN octet_length(payload) BETWEEN 1 AND 65536 THEN hex(payload) END
         FROM stg.capture_parts WHERE generation = '{generation}'::UUID ORDER BY ordinal LIMIT 33"
    ))?;
    if parts.len() as u64 != count {
        return Err("Incomplete capture upload".into());
    }
    let mut stream = Vec::new();
    for (index, part) in parts.iter().enumerate() {
        if part[0].as_u64() != Some(index as u64) {
            return Err("Incomplete capture upload".into());
        }
        let hex = part[1].as_str().ok_or("Invalid capture part length")?;
        for pair in hex.as_bytes().as_chunks::<2>().0 {
            stream.push(u8::from_str_radix(std::str::from_utf8(pair)?, 16)?);
        }
    }
    Ok((header, stream))
}

fn publish(conn: &Connection, generation: &str, instance: &str) -> Result<String> {
    let (submission, stream) = upload(conn, generation)?;
    if submission.instance_id != instance {
        return Err("Publication fixture binding differs".into());
    }
    let target = submission
        .target
        .strip_prefix("main.")
        .unwrap_or(&submission.target);
    let atoms = target == "all" || atom_target(target);
    let graph = target == "all"
        || matches!(
            target,
            "realization_graph"
                | "import_nodes"
                | "module_imports"
                | "import_edges"
                | "package_imports"
                | "package_external_imports"
                | "test_edges"
                | "tested_by_edges"
                | "import_read_issues"
                | "component_metrics"
                | "package_audit"
                | "boundary_declarations"
                | "code_access_findings"
                | "state_effect_findings"
                | "call_sites"
                | "_anechoic_import_cache.sources"
                | "_anechoic_import_cache.sites"
                | "_anechoic_import_cache.version"
        );
    let result = target == "workbench_results" || results::selector(target).is_some();
    if !(atoms || graph || result)
        || !submission.selection.is_null()
        || submission.has_graph != graph
        || submission.has_capture != atoms
    {
        return Err("Unsupported standalone rebuild scope".into());
    }
    conn.exec(
        "CREATE TABLE IF NOT EXISTS ops.c115_rebuild_basis (
        singleton BOOLEAN PRIMARY KEY CHECK (singleton),
        atom_epoch UBIGINT NOT NULL, graph_epoch UBIGINT NOT NULL
    )",
    )?;
    conn.exec("INSERT INTO ops.c115_rebuild_basis VALUES (true, 1, 0) ON CONFLICT DO NOTHING")?;
    if conn.read_in_transaction("SELECT atom_epoch, graph_epoch FROM ops.c115_rebuild_basis")?
        != vec![vec![
            json!(submission.atom_epoch),
            json!(submission.graph_epoch),
        ]]
    {
        return Err(STALE.into());
    }
    let model = conn.read_in_transaction(
        "SELECT model_sha256 FROM ops.source_generations WHERE scope = 'atoms'",
    )?;
    if model != vec![vec![json!(submission.model_pin.1)]] {
        return Err("Publication Model digest differs from the fixture".into());
    }

    if result {
        if !stream.is_empty() {
            return Err("Unexpected Result rebuild frames".into());
        }
        return Ok(submission.target);
    }
    let frames = stream
        .strip_suffix(b"\n")
        .ok_or("Incomplete rebuild stream")?;
    let mut frames = frames.split(|byte| *byte == b'\n');
    let graph_frame: Option<GraphFrame> = if graph {
        Some(serde_json::from_slice(
            frames.next().ok_or("Missing Graph frame")?,
        )?)
    } else {
        None
    };
    if atoms {
        atom_capture::publish(conn, &submission.model_pin.0, frames)?;
        conn.execute_write(
            "UPDATE ops.source_generations SET generation = ?::UUID
             WHERE scope IN ('atoms', 'atoms_foreground', 'atoms_archive')",
            &[json!(generation)],
        )?;
    } else if frames.next().is_some() {
        return Err("Trailing rebuild frames".into());
    }
    if let Some(frame) = graph_frame {
        write_graph(conn, generation, instance, &frame.result)?;
    }
    conn.execute_write(
        "UPDATE ops.c115_rebuild_basis SET atom_epoch = atom_epoch + ?, graph_epoch = graph_epoch + ?",
        &[json!(u64::from(atoms)), json!(u64::from(graph))],
    )?;
    Ok(submission.target)
}

fn atom_target(target: &str) -> bool {
    matches!(
        target,
        "atoms"
            | "relations"
            | "native_references"
            | "components"
            | "component_seeds"
            | "atom_schema_issues"
            | "scope_units"
            | "internal.reference"
            | "internal.native_exact_refs"
            | "internal.native_frontier"
    )
}

fn write_graph(conn: &Connection, generation: &str, instance: &str, graph: &Graph) -> Result<()> {
    let capture = &graph.capture;
    let actions = &capture.actions;
    let current_sources = conn.read_in_transaction(
        "SELECT relative_path, sha256, signature FROM src.realization_sources",
    )?;
    let previous: BTreeMap<_, _> = current_sources
        .iter()
        .map(|r| {
            (
                r[0].as_str().unwrap_or_default(),
                (r[1].as_str(), r[2].as_str()),
            )
        })
        .collect();
    let changed: BTreeSet<_> = capture
        .sources
        .iter()
        .filter_map(|(path, source)| {
            (previous.get(path.as_str())
                != Some(&(
                    Some(source.sha256.as_str()),
                    Some(source.source.signature.as_str()),
                )))
            .then_some(path)
        })
        .collect();
    let removed: BTreeSet<_> = previous
        .keys()
        .copied()
        .filter(|path| !capture.sources.contains_key(*path))
        .collect();
    let reused: BTreeSet<_> = capture
        .sources
        .keys()
        .filter(|p| !changed.contains(p))
        .collect();
    if capture.mode != "full"
        || capture.coverage.complete != ["."]
        || !capture.coverage.incomplete.is_empty()
        || !capture.hashes_complete
        || !capture.failures.is_empty()
        || !capture.bindings.is_empty()
        || !actions.moved.is_empty()
        || changed != actions.replaced.iter().collect()
        || changed != graph.changed.keys().collect()
        || reused != actions.reused.iter().collect()
        || removed != actions.removed.iter().map(String::as_str).collect()
        || removed != graph.removed.iter().map(String::as_str).collect()
        || !graph.trace.0.is_empty()
    {
        return Err("Unsupported or inconsistent standalone Graph capture".into());
    }
    for (path, source) in &graph.changed {
        if source != &capture.sources[path].source {
            return Err("Graph change and source records differ".into());
        }
    }
    let test_packages: BTreeSet<_> = graph.facts.4.iter().map(String::as_str).collect();
    let packages: BTreeSet<_> = graph
        .facts
        .0
        .iter()
        .filter(|row| row.get(1) == Some(&json!("package")))
        .filter_map(|row| row.first().and_then(Value::as_str))
        .collect();
    if !test_packages.is_subset(&packages) {
        return Err("Test package has no captured package node".into());
    }
    let nodes: Vec<_> = graph
        .facts
        .0
        .iter()
        .map(|row| {
            let mut row = row.clone();
            let is_test = row
                .first()
                .and_then(Value::as_str)
                .is_some_and(|key| test_packages.contains(key));
            row.push(if is_test {
                json!("Test Package")
            } else {
                Value::Null
            });
            row
        })
        .collect();
    let mut tests = Vec::new();
    let mut tested_by = Vec::new();
    let mut package_tests = Vec::new();
    let mut package_tested_by = Vec::new();
    let mut component_tests = Vec::new();
    let mut component_tested_by = Vec::new();
    for [source, target] in &graph.facts.3 {
        if !test_packages.contains(source.as_str()) {
            return Err("Test edge has no captured test package".into());
        }
        let row = vec![json!(source), json!(target)];
        let reversed = vec![json!(target), json!(source)];
        if packages.contains(target.as_str()) {
            package_tests.push(row.clone());
            package_tested_by.push(reversed.clone());
        } else {
            let found = conn.read_params_in_transaction(
                "SELECT 1 FROM internal.reference WHERE kind = 'Component' AND ref = ?",
                &[json!(target)],
            )?;
            if found.is_empty() {
                return Err("Test edge has no Component endpoint in the fixture".into());
            }
            component_tests.push(vec![json!(source), json!("Component"), json!(target)]);
            component_tested_by.push(vec![json!("Component"), json!(target), json!(source)]);
        }
        tests.push(row);
        tested_by.push(reversed);
    }
    for (table, fields, rows) in [
        ("main.import_nodes", "?,?,?,?,?,?,?", nodes.as_slice()),
        ("main.module_imports", "?,?,?,?,?,?,?,?", &graph.facts.1),
        ("main.import_edges", "?,?,?,?", &graph.facts.2),
        ("main.test_edges", "?,?", &tests),
        ("main.tested_by_edges", "?,?", &tested_by),
        ("realization_internal.package_tests", "?,?", &package_tests),
        (
            "realization_internal.package_tested_by",
            "?,?",
            &package_tested_by,
        ),
        (
            "realization_internal.component_tests",
            "?,?,?",
            &component_tests,
        ),
        (
            "realization_internal.component_tested_by",
            "?,?,?",
            &component_tested_by,
        ),
        (
            "main.boundary_declarations",
            "?,?,?,?,?,?,?,?::JSON,?::JSON,?::JSON",
            &graph.boundaries.0,
        ),
        (
            "main.code_access_findings",
            "?,?,?,?,?,?,?",
            &graph.boundaries.1,
        ),
        (
            "main.state_effect_findings",
            "?,?,?,?,?,?::JSON,?,?,?::JSON,?::JSON,?",
            &graph.boundaries.2,
        ),
        (
            "main.call_sites",
            "?,?,?,?,?,?,?,?,?,?,?,?,?,?",
            &graph.call_sites,
        ),
    ] {
        conn.exec(&format!("DELETE FROM {table}"))?;
        let insert = format!("INSERT INTO {table} VALUES ({fields})");
        for row in rows {
            let params = fields
                .split(',')
                .zip(row)
                .map(|(field, value)| {
                    if field == "?::JSON" && !value.is_null() && !value.is_string() {
                        json!(value.to_string())
                    } else {
                        value.clone()
                    }
                })
                .collect::<Vec<_>>();
            if row.len() != fields.split(',').count() {
                return Err("Graph fact has an invalid column count".into());
            }
            conn.execute_write(&insert, &params)?;
        }
    }
    // These facts require extra DuckPGQ and trace handling. Reject a nonempty basis.
    for table in [
        "import_read_issues",
        "stg.realization_bindings",
        "ops.ingestion_issues_realization",
    ] {
        if conn.read_in_transaction(&format!("SELECT count(*) FROM {table}"))?
            != vec![vec![json!(0)]]
        {
            return Err("Unsupported retained Graph evidence".into());
        }
    }
    for path in actions.replaced.iter().chain(&actions.removed) {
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
    for path in &actions.replaced {
        let entry = &capture.sources[path];
        let s = &entry.source;
        conn.execute_write(
            "INSERT INTO src.realization_sources VALUES (?, ?, ?)",
            &[json!(path), json!(entry.sha256), json!(s.signature)],
        )?;
        conn.execute_write(
            "INSERT INTO stg.realization_files VALUES (?, ?, ?, ?, ?::JSON::STRUCT(
            module VARCHAR, name VARCHAR, level INTEGER, line INTEGER, \"column\" INTEGER,
            type_only BOOLEAN, previous_image BOOLEAN)[], ?::JSON::STRUCT(
            source VARCHAR, name VARCHAR, line INTEGER, \"column\" INTEGER)[], ?::JSON::STRUCT(
            name VARCHAR, line INTEGER, \"column\" INTEGER)[])",
            &[
                json!(path),
                json!(s.language),
                json!(s.status),
                json!(s.error_message),
                json!(serde_json::to_string(&s.imports)?),
                json!(serde_json::to_string(&s.forwarded)?),
                json!(serde_json::to_string(&s.named_uses)?),
            ],
        )?;
        conn.execute_write(
            "INSERT INTO _anechoic_import_cache.sources VALUES (?, ?, ?, ?, ?)",
            &[
                json!(path),
                json!(s.language),
                json!(s.status),
                json!(s.signature),
                json!(s.error_message),
            ],
        )?;
        for (ordinal, site) in s.imports.iter().enumerate() {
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
    }
    conn.execute_write(
        "UPDATE ops.realization_source_generation SET generation = ?::UUID, instance_id = ?,
         replaced = ?::JSON::VARCHAR[], reused = ?::JSON::VARCHAR[], removed = ?::JSON::VARCHAR[],
         source_count = ?, observed_at = current_timestamp WHERE scope = 'realization'",
        &[
            json!(generation),
            json!(instance),
            json!(serde_json::to_string(&actions.replaced)?),
            json!(serde_json::to_string(&actions.reused)?),
            json!(serde_json::to_string(&actions.removed)?),
            json!(capture.sources.len()),
        ],
    )?;
    conn.execute_write(
        "UPDATE ops.realization_binding_generation SET generation = ?::UUID, instance_id = ?
         WHERE scope = 'realization_bindings'",
        &[json!(generation), json!(instance)],
    )?;
    for (component, measurement) in &graph.measurements {
        let [code, code_lines, tests, test_lines, assets, asset_lines] = measurement.map(u64::from);
        for (denominator, bytes, lines) in [
            ("implementation", code, code_lines),
            ("test_code", tests, test_lines),
            ("test_assets", assets, asset_lines),
            ("tests", tests + assets, test_lines + asset_lines),
            (
                "implementation_and_tests",
                code + tests + assets,
                code_lines + test_lines + asset_lines,
            ),
        ] {
            conn.execute_write(
                "UPDATE main.component_metrics SET realization_kb = ? / 1000, realization_lines = ?,
                 spec_full_kb_ratio = round(spec_full_kb * 1000) / nullif(?, 0),
                 spec_body_kb_ratio = round(spec_body_kb * 1000) / nullif(?, 0),
                 spec_body_lines_ratio = spec_body_lines / nullif(?, 0)
                 WHERE component_id = ? AND denominator = ?",
                &[json!(bytes), json!(lines), json!(bytes), json!(bytes), json!(lines),
                    json!(component), json!(denominator)],
            )?;
        }
    }
    for (package, status) in &graph.trace.1 {
        conn.execute_write(
            "UPDATE main.package_audit SET binding_status = ? WHERE relative_path = ?",
            &[json!(status), json!(package)],
        )?;
    }
    Ok(())
}
