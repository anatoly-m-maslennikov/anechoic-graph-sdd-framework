use crate::{
    State, atom_capture,
    database::{Connection, Result},
    realization_capture::{Capture, CaptureFailure, Source},
    results,
};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{
    collections::{BTreeMap, BTreeSet},
    sync::atomic::Ordering,
};
use uuid::Uuid;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Request {
    generation: String,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Startup {
    pub(crate) instance_id: String,
    pub(crate) model_pin: (String, String, String),
    pub(crate) selection: Option<atom_capture::startup::Selection>,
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
#[serde(untagged)]
enum GraphFrame {
    Success(Box<GraphResult>),
    Failure(CaptureFailure),
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct GraphResult {
    result: Graph,
}

type SqlRows = Vec<Vec<Value>>;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Graph {
    capture: Capture,
    changed: BTreeMap<String, Source>,
    removed: Vec<String>,
    facts: (SqlRows, SqlRows, SqlRows, Vec<[String; 2]>, Vec<String>),
    boundaries: (SqlRows, SqlRows, SqlRows),
    call_sites: SqlRows,
    trace: (SqlRows, BTreeMap<String, String>),
    measurements: BTreeMap<String, [u32; 6]>,
}

const STALE: &str = "Rebuild publication basis has changed";

fn receipt(status: u16, code: &str, message: &str) -> (u16, Value) {
    (status, json!({"error":{"code":code,"message":message}}))
}

pub fn handle(state: &State, body: &[u8], atoms: bool) -> (u16, Value) {
    let Ok(request) = serde_json::from_slice::<Request>(body) else {
        return receipt(400, "value_error", "Invalid publication upload reference");
    };
    let unavailable = || receipt(503, "workbench_unavailable", "Workbench unavailable");
    let Ok(mut workspace) = state.workspaces.lock() else {
        return unavailable();
    };
    let Ok(_publication) = state.publication.write() else {
        return unavailable();
    };
    let Ok(_unsaved) = state.unsaved_run.write() else {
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
    if atoms {
        let result = upload(&conn, &generation).and_then(|(header, stream)| {
            atom_capture::delta::publish(&conn, &generation, &state.instance, &header, &stream)
        });
        return match conn.finish(result) {
            Ok(epoch) => (200, json!({"result":{"accepted":true,"epoch":epoch}})),
            Err(error) if error.is::<atom_capture::delta::Stale>() => {
                receipt(409, "stale_projection_basis", &error.to_string())
            }
            Err(error) if error.is::<atom_capture::DiscoveryFailure>() => {
                let error = error.downcast::<atom_capture::DiscoveryFailure>().unwrap();
                if error.record(&conn).is_err() {
                    return unavailable();
                }
                receipt(400, "value_error", &error.to_string())
            }
            Err(error) => receipt(400, "value_error", &error.to_string()),
        };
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
            let ids = results::install_refresh(state, &mut registry, &mut workspace, staged, false);
            (
                200,
                json!({"result":{"status":"ready","target":target,"result_ids":ids}}),
            )
        }
        Err(err) if err.is::<atom_capture::DiscoveryFailure>() => {
            let error = err
                .downcast_ref::<atom_capture::DiscoveryFailure>()
                .unwrap();
            if error.record(&conn).is_err() {
                return unavailable();
            }
            receipt(400, "value_error", &error.to_string())
        }
        Err(err) if err.is::<CaptureFailure>() => {
            let error = err.downcast_ref::<CaptureFailure>().unwrap();
            if error.record(&conn).is_err() {
                return unavailable();
            }
            receipt(400, "value_error", &error.to_string())
        }
        Err(err) if err.is::<atom_capture::InvalidCapture>() => {
            receipt(400, "value_error", &err.to_string())
        }
        Err(err) if err.to_string() == STALE => receipt(409, "stale_projection_basis", STALE),
        Err(err) => {
            eprintln!("C115 rebuild rolled back: {err}");
            receipt(400, "query_error", "Rebuild publication failed")
        }
    }
}

pub(crate) fn init_epochs(conn: &Connection) -> Result<()> {
    conn.exec(
        "CREATE TABLE IF NOT EXISTS ops.c115_rebuild_basis (
        singleton BOOLEAN PRIMARY KEY CHECK (singleton),
        atom_epoch UBIGINT NOT NULL, graph_epoch UBIGINT NOT NULL
    )",
    )?;
    conn.exec("INSERT INTO ops.c115_rebuild_basis VALUES (true, 1, 0) ON CONFLICT DO NOTHING")?;
    Ok(())
}

pub fn startup(state: &State, body: &[u8]) -> (u16, Value) {
    let Ok(request) = serde_json::from_slice::<Request>(body) else {
        return receipt(400, "value_error", "Invalid publication upload reference");
    };
    let Ok(generation) = Uuid::parse_str(&request.generation) else {
        return receipt(400, "value_error", "Invalid publication generation");
    };
    let unavailable = || receipt(503, "workbench_unavailable", "Workbench unavailable");
    let Ok(conn) = state.writer.lock() else {
        return unavailable();
    };
    if !state.await_startup.load(Ordering::Acquire) {
        return receipt(400, "value_error", "Startup publication is unavailable");
    }
    let result = conn.transaction(|| seed_startup(&conn, &generation.to_string(), &state.instance));
    match result {
        Ok(()) => {
            state.await_startup.store(false, Ordering::Release);
            (200, json!({"result":{"accepted":true}}))
        }
        Err(error) if error.is::<atom_capture::DiscoveryFailure>() => {
            let error = error.downcast::<atom_capture::DiscoveryFailure>().unwrap();
            if atom_capture::startup::prepare_diagnostics(&conn)
                .and_then(|()| error.record(&conn))
                .is_err()
            {
                return unavailable();
            }
            receipt(400, "value_error", &error.to_string())
        }
        Err(error) if error.is::<CaptureFailure>() => {
            let error = error.downcast::<CaptureFailure>().unwrap();
            if atom_capture::startup::prepare_diagnostics(&conn)
                .and_then(|()| error.record(&conn))
                .is_err()
            {
                return unavailable();
            }
            receipt(400, "value_error", &error.to_string())
        }
        Err(error) => receipt(400, "value_error", &error.to_string()),
    }
}

pub(crate) fn model_pin_matches(conn: &Connection, pin: &(String, String, String)) -> Result<bool> {
    let present = conn.read_in_transaction(
        "SELECT count(*) FROM information_schema.tables WHERE table_catalog=current_database()
         AND table_schema='ops' AND table_name='c115_model_pin'",
    )? == vec![vec![json!(1)]];
    if !present {
        // A legacy frozen checkpoint records only the Model content digest.
        return Ok(true);
    }
    Ok(conn.read_in_transaction(
        "SELECT model_path, digest, generation_digest FROM ops.c115_model_pin",
    )? == vec![vec![json!(pin.0), json!(pin.1), json!(pin.2)]])
}

fn seed_startup(conn: &Connection, generation: &str, instance: &str) -> Result<()> {
    let (header, stream) = upload(conn, generation)?;
    let header = serde_json::from_str(&header)?;
    seed_startup_capture(conn, generation, instance, &header, stream.as_slice(), None)
}

pub(crate) fn seed_startup_capture(
    conn: &Connection,
    generation: &str,
    instance: &str,
    header: &Startup,
    stream: impl std::io::BufRead,
    admitted: Option<&crate::typed_publication::Binding>,
) -> Result<()> {
    let cold = conn.read_in_transaction(
        "SELECT count(*) FROM information_schema.tables WHERE table_catalog=current_database()
         AND table_schema='ops' AND table_name='source_generations'",
    )? == vec![vec![json!(0)]];
    let digests_match = [&header.model_pin.1, &header.model_pin.2]
        .iter()
        .all(|digest| atom_capture::valid_digest(digest));
    let model_matches = cold
        || conn.read_in_transaction(
            "SELECT model_sha256 FROM ops.source_generations WHERE scope = 'atoms'",
        )? == vec![vec![json!(header.model_pin.1)]];
    if header.instance_id != instance
        || !digests_match
        || !model_matches
        || !model_pin_matches(conn, &header.model_pin)?
    {
        return Err("Publication Project or Model binding differs".into());
    }
    let capture_root = atom_capture::startup::capture_root(&header.model_pin.0)?;
    if let Some(selection) = &header.selection {
        selection.check_binding(instance, capture_root, &header.model_pin.0)?;
    }
    let retained = conn.read_in_transaction(
        "SELECT count(*) FROM information_schema.tables
         WHERE table_catalog=current_database()
           AND table_schema='ops' AND table_name='c115_rebuild_basis'",
    )? == vec![vec![json!(1)]];
    let mut frames = atom_capture::frames::read(stream);
    let pending = atom_capture::publish(
        conn,
        &header.model_pin.0,
        frames.by_ref(),
        atom_capture::CaptureMode::Startup {
            cold: cold.then_some((generation, instance, &header.model_pin.1)),
            root: capture_root,
            selection: header.selection.as_ref(),
            admitted,
        },
    )?;
    if pending.is_some() && !cold {
        return Err("Retained Atom generation requires a complete startup capture".into());
    }
    atom_capture::startup_receipts(conn, generation, pending)?;
    init_epochs(conn)?;
    let graph = frames.next().transpose()?;
    if admitted.is_some() && graph.is_some() {
        return Err("Typed startup excludes Graph and trailing frames".into());
    }
    let graph = graph
        .as_deref()
        .map(serde_json::from_slice::<GraphFrame>)
        .transpose()?;
    if frames.next().is_some() {
        return Err("Trailing startup publication frames".into());
    }
    let graph_increment = u64::from(retained && graph.is_some());
    match graph {
        Some(GraphFrame::Success(frame)) => {
            write_graph(conn, generation, instance, &frame.result)?;
        }
        Some(GraphFrame::Failure(error)) => return Err(Box::new(error)),
        None => {}
    }
    if cold {
        conn.exec(
            "CREATE TABLE ops.c115_model_pin (model_path VARCHAR NOT NULL, digest VARCHAR NOT NULL,
         generation_digest VARCHAR NOT NULL)",
        )?;
        conn.execute_write(
            "INSERT INTO ops.c115_model_pin VALUES (?, ?, ?)",
            &[
                json!(header.model_pin.0),
                json!(header.model_pin.1),
                json!(header.model_pin.2),
            ],
        )?;
        atom_capture::startup::register_graph(
            conn,
            &atom_capture::native::graph_edges(conn, admitted)?,
        )?;
    }
    conn.execute_write(
        "UPDATE ops.c115_rebuild_basis SET atom_epoch = atom_epoch + ?, graph_epoch = graph_epoch + ?",
        &[json!(u64::from(retained)), json!(graph_increment)],
    )
}

fn upload(conn: &Connection, generation: &str) -> Result<(String, Vec<u8>)> {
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
    let header = record[1].as_str().ok_or("Invalid submission")?.to_owned();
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
    let (header, stream) = upload(conn, generation)?;
    let submission: Submission = serde_json::from_str(&header)?;
    if submission.instance_id != instance {
        return Err("Publication fixture binding differs".into());
    }
    let target = submission
        .target
        .strip_prefix("main.")
        .unwrap_or(&submission.target);
    let atoms = target == "all" || atom_target(target);
    let graph = target == "all" || graph_target(target);
    let result = target == "workbench_results" || results::selector(target).is_some();
    if !(atoms || graph || result)
        || !submission.selection.is_null()
        || submission.has_graph != graph
        || submission.has_capture != atoms
    {
        return Err("Unsupported standalone rebuild scope".into());
    }
    init_epochs(conn)?;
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
    if model != vec![vec![json!(submission.model_pin.1)]]
        || !model_pin_matches(conn, &submission.model_pin)?
    {
        return Err("Publication Model digest differs from the fixture".into());
    }

    if result {
        if !stream.is_empty() {
            return Err("Unexpected Result rebuild frames".into());
        }
        return Ok(submission.target);
    }
    let mut frames = atom_capture::frames::read(stream.as_slice());
    let graph_frame: Option<GraphFrame> = if graph {
        Some(serde_json::from_slice(
            &frames.next().ok_or("Missing Graph frame")??,
        )?)
    } else {
        None
    };
    if atoms {
        atom_capture::publish(
            conn,
            &submission.model_pin.0,
            frames.by_ref(),
            atom_capture::CaptureMode::Complete,
        )?;
        atom_capture::full_receipts(conn, generation)?;
    } else if frames.next().is_some() {
        return Err("Trailing rebuild frames".into());
    }
    match graph_frame {
        Some(GraphFrame::Success(frame)) => write_graph(conn, generation, instance, &frame.result)?,
        Some(GraphFrame::Failure(error)) => return Err(Box::new(error)),
        None => {}
    }
    conn.execute_write(
        "UPDATE ops.c115_rebuild_basis SET atom_epoch = atom_epoch + ?, graph_epoch = graph_epoch + ?",
        &[json!(u64::from(atoms)), json!(u64::from(graph))],
    )?;
    Ok(submission.target)
}

pub(crate) fn graph_target(target: &str) -> bool {
    matches!(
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
            | "implementation_rmedo"
            | "boundary_declarations"
            | "code_access_findings"
            | "state_effect_findings"
            | "call_sites"
            | "_anechoic_import_cache.sources"
            | "_anechoic_import_cache.sites"
            | "_anechoic_import_cache.version"
    )
}

pub(crate) fn atom_target(target: &str) -> bool {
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

pub(crate) fn check_graph_frame(frame: &[u8]) -> Result<()> {
    if let GraphFrame::Success(frame) = serde_json::from_slice::<GraphFrame>(frame)? {
        frame.result.capture.check_rebuild_coverage()?;
    }
    Ok(())
}

pub(crate) fn read_graph(frame: &[u8]) -> Result<Graph> {
    match serde_json::from_slice(frame)? {
        GraphFrame::Success(frame) => {
            frame.result.capture.check_rebuild_coverage()?;
            Ok(frame.result)
        }
        GraphFrame::Failure(error) => Err(Box::new(error)),
    }
}

pub(crate) fn read_fragmented_graph(input: impl std::io::Read) -> Result<Graph> {
    // Producer failures on expanded uploads take the typed refusal path.
    let GraphResult { result } = serde_json::from_reader(input)
        .map_err(|error| format!("Expected fragmented Graph success: {error}"))?;
    result.capture.check_rebuild_coverage()?;
    Ok(result)
}

pub(crate) fn clear_graph(conn: &Connection) -> Result<()> {
    conn.exec(
        "DELETE FROM main.import_nodes;
         DELETE FROM main.module_imports;
         DELETE FROM main.import_edges;
         DELETE FROM main.import_read_issues;
         DELETE FROM main.test_edges;
         DELETE FROM main.tested_by_edges;
         DELETE FROM main.boundary_declarations;
         DELETE FROM main.code_access_findings;
         DELETE FROM main.state_effect_findings;
         DELETE FROM main.call_sites;
         DELETE FROM main.implementation_rmedo;
         DELETE FROM realization_internal.package_tests;
         DELETE FROM realization_internal.package_tested_by;
         DELETE FROM realization_internal.component_tests;
         DELETE FROM realization_internal.component_tested_by;
         DELETE FROM _anechoic_import_cache.sources;
         DELETE FROM _anechoic_import_cache.sites;
         DELETE FROM _anechoic_import_cache.version;
         DELETE FROM src.realization_sources;
         DELETE FROM stg.realization_files;
         DELETE FROM stg.realization_bindings;
         DELETE FROM ops.realization_source_generation;
         DELETE FROM ops.realization_binding_generation;
         DELETE FROM ops.ingestion_issues_realization",
    )
}

pub(crate) fn write_graph(
    conn: &Connection,
    generation: &str,
    instance: &str,
    graph: &Graph,
) -> Result<()> {
    if graph.facts.0.iter().any(|row| {
        row.get(1) == Some(&json!("module"))
            && row
                .get(3)
                .and_then(Value::as_str)
                .is_some_and(|path| !graph.capture.has_source(path))
    }) {
        return Err("Captured module has no source evidence".into());
    }
    graph
        .capture
        .publish(conn, generation, instance, &graph.changed, &graph.removed)?;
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
    conn.exec("DELETE FROM main.implementation_rmedo")?;
    for trace in &graph.trace.0 {
        conn.execute_write(
            "INSERT INTO main.implementation_rmedo VALUES (?, ?, ?, ?, ?)",
            trace,
        )?;
    }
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
