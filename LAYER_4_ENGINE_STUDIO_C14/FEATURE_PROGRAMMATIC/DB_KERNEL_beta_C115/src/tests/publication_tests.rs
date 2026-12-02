use super::*;

const INSTANCE: &str = "frozen-publication";
const ROUTE: &str = "/database/rebuild-publication";
const GENERATION: &str = "fae6e38a-0ab2-4f55-8f67-63fd4cd034a1";
const IMPORTS: &str =
    "SELECT relative_path FROM import_nodes WHERE kind = 'module' ORDER BY relative_path";
const GRAPH: &str = "SELECT source_path, target_key FROM GRAPH_TABLE(anechoic
    MATCH (s:ImportNode)-[e:Imports]->(t:ImportNode)
    COLUMNS (s.relative_path AS source_path, t.node_key AS target_key))
    WHERE source_path = 'pkg/later.py' ORDER BY target_key";
const BASIS: &str = "SELECT scope, generation::VARCHAR FROM ops.source_generations
    UNION ALL SELECT 'realization', generation::VARCHAR FROM ops.realization_source_generation
    UNION ALL SELECT 'bindings', generation::VARCHAR FROM ops.realization_binding_generation
    ORDER BY 1";

fn operation(socket: &str, name: &str, args: Value) -> Value {
    call(
        socket,
        "/database",
        json!({
            "instance_id":INSTANCE, "operation":name,
            "args":args, "kwargs":{"page_size":1, "result_delivery":"inline"}
        }),
        None,
    )
    .1
}

fn retain(socket: &str, sql: &str) -> String {
    operation(socket, "run", json!([sql]))["result"]["query_id"]
        .as_str()
        .expect("retained Run")
        .to_owned()
}

fn rows(socket: &str, sql: &str) -> Value {
    let (status, response) = read(socket, INSTANCE, sql);
    assert_eq!(status, 200, "{response}");
    response["result"]["rows"].clone()
}

#[test]
#[ignore = "requires the hash-verified frozen database and staged upload"]
fn frozen_rebuild_publishes_graph_and_results_atomically() {
    let root = env::temp_dir().join(format!("c115-pub-{}", uuid::Uuid::new_v4().simple()));
    fs::create_dir(&root).unwrap();
    struct Cleanup(std::path::PathBuf);
    impl Drop for Cleanup {
        fn drop(&mut self) {
            let _ = fs::remove_dir_all(&self.0);
        }
    }
    let _cleanup = Cleanup(root.clone());
    let path = root.join("project.duckdb");
    fs::copy(env::var("C115_FROZEN_DB").unwrap(), &path).unwrap();
    let path = path.to_str().unwrap();
    let state = fixture_base(INSTANCE, path, false);
    let socket = start(Arc::clone(&state));
    let before = rows(&socket, BASIS);
    let imports_id = retain(&socket, IMPORTS);
    let dependent_id = retain(
        &socket,
        &format!(
            "SELECT relative_path FROM workbench_results.query_{imports_id} ORDER BY relative_path"
        ),
    );
    let failing_id = retain(
        &socket,
        "SELECT CASE WHEN EXISTS (
        SELECT 1 FROM import_nodes WHERE relative_path = 'pkg/later.py'
    ) THEN error('fixture forces late rollback') ELSE 1 END AS marker",
    );
    let graph_id = retain(&socket, GRAPH);
    let artifact = std::path::PathBuf::from(env::var("C115_REBUILD_ARTIFACT").unwrap());
    let mut header: Value =
        serde_json::from_slice(&fs::read(artifact.join("submission.json")).unwrap()).unwrap();
    header["instance_id"] = json!(INSTANCE);
    let stream = fs::read(artifact.join("upload-stream.bin")).unwrap();
    let hex: String = stream.iter().map(|b| format!("{b:02x}")).collect();
    let request = json!({"generation":GENERATION});
    let publish = || call(&socket, ROUTE, request.clone(), Some("secret"));
    assert_eq!(call(&socket, ROUTE, request.clone(), None).0, 403);
    assert_eq!(publish().0, 400);

    let (status, response) = write(
        &socket,
        INSTANCE,
        json!([
            {"sql":"CREATE TABLE ops.capture_uploads (generation UUID PRIMARY KEY, part_count BIGINT, submission VARCHAR)", "parameters":[]},
            {"sql":"CREATE TABLE stg.capture_parts (generation UUID, ordinal BIGINT, payload BLOB, PRIMARY KEY (generation, ordinal))", "parameters":[]},
            {"sql":"INSERT INTO ops.capture_uploads VALUES (?::UUID, 2, ?)", "parameters":[GENERATION, header.to_string()]},
            {"sql":"INSERT INTO stg.capture_parts VALUES (?::UUID, 0, unhex(?))", "parameters":[GENERATION, hex]}
        ]),
        Some("secret"),
    );
    assert_eq!(status, 200, "{response}");
    assert_eq!(publish().0, 400, "missing second part");
    assert_eq!(rows(&socket, BASIS), before);
    let update_header = |header: &Value| {
        assert_eq!(write(&socket, INSTANCE, json!([
            {"sql":"UPDATE ops.capture_uploads SET part_count = 1, submission = ?", "parameters":[header.to_string()]}
        ]), Some("secret")).0, 200);
    };
    header["graph_epoch"] = json!(4);
    update_header(&header);
    assert_eq!(publish().0, 409);
    header["graph_epoch"] = json!(0);
    header["instance_id"] = json!("other");
    update_header(&header);
    assert_eq!(publish().0, 400, "foreign submission");
    header["instance_id"] = json!(INSTANCE);
    update_header(&header);
    assert_eq!(
        publish().0,
        400,
        "retained query fails on the staged projection"
    );
    assert_eq!(rows(&socket, BASIS), before);
    assert_eq!(rows(&socket, GRAPH), json!([]));
    assert_eq!(
        rows(&socket, "SELECT count(*) FROM src.realization_sources"),
        json!([[2]])
    );
    assert_eq!(
        operation(&socket, "page", json!([failing_id, 0]))["result"]["rows"],
        json!([[1]])
    );
    assert_eq!(
        operation(&socket, "page", json!([dependent_id, 1]))["result"]["rows"],
        json!([["pkg/seed.py"]])
    );
    state.results.lock().unwrap().remove(&failing_id);

    let (entered_tx, entered_rx) = mpsc::channel();
    let (release_tx, release_rx) = mpsc::channel();
    *state.pause.lock().unwrap() = Some((entered_tx, release_rx));
    let publish_socket = socket.path.clone();
    let writer = thread::spawn(move || call(&publish_socket, ROUTE, request, Some("secret")));
    entered_rx.recv_timeout(Duration::from_secs(5)).unwrap();

    *state.read_barrier.lock().unwrap() = Some(Arc::new(std::sync::Barrier::new(2)));
    let read_a = socket.path.clone();
    let read_b = socket.path.clone();
    let first = thread::spawn(move || rows(&read_a, BASIS));
    let second = thread::spawn(move || rows(&read_b, GRAPH));
    assert_eq!(first.join().unwrap(), before);
    assert_eq!(second.join().unwrap(), json!([]));
    *state.read_barrier.lock().unwrap() = None;
    assert_eq!(
        operation(&socket, "page", json!([imports_id, 1]))["result"]["rows"],
        json!([["pkg/seed.py"]])
    );

    release_tx.send(()).unwrap();
    let (status, response) = writer.join().unwrap();
    assert_eq!(status, 200, "{response}");
    let replacement = &response["result"]["result_ids"];
    assert_eq!(replacement.as_object().unwrap().len(), 3);
    for old in [&imports_id, &dependent_id] {
        let new = replacement[old].as_str().unwrap();
        assert_ne!(new, old);
        assert!(
            operation(&socket, "page", json!([old, 0]))
                .get("error")
                .is_some()
        );
        assert_eq!(
            operation(&socket, "page", json!([new, 1]))["result"]["rows"],
            json!([["pkg/later.py"]])
        );
    }
    let expected_graph = json!([["pkg/later.py", "package:external:json"]]);
    assert_eq!(
        operation(&socket, "page", json!([replacement[&graph_id], 0]))["result"]["rows"],
        expected_graph
    );
    for _ in 0..2 {
        assert_eq!(rows(&socket, GRAPH), expected_graph);
    }
    let committed = json!([
        ["atoms", GENERATION],
        ["atoms_archive", GENERATION],
        ["atoms_foreground", GENERATION],
        ["bindings", GENERATION],
        ["realization", GENERATION]
    ]);
    assert_eq!(rows(&socket, BASIS), committed);
    assert_eq!(
        rows(
            &socket,
            "SELECT atom_epoch, graph_epoch FROM ops.c115_rebuild_basis"
        ),
        json!([[2, 1]])
    );
    drop(socket);
    drop(state);

    let restarted = start(fixture_base(INSTANCE, path, false));
    assert_eq!(rows(&restarted, BASIS), committed);
    assert_eq!(
        call(
            &restarted,
            ROUTE,
            json!({"generation":GENERATION}),
            Some("secret")
        )
        .0,
        409
    );
    assert_eq!(rows(&restarted, GRAPH), expected_graph);
    let control = root.join("current-rebuilt.duckdb");
    fs::copy(env::var("C115_CURRENT_REBUILT_DB").unwrap(), &control).unwrap();
    let control = start(fixture_base(INSTANCE, control.to_str().unwrap(), false));
    for sql in [BASIS, GRAPH] {
        assert_eq!(rows(&restarted, sql), rows(&control, sql), "{sql}");
    }
    for table in [
        "atoms",
        "relations",
        "import_nodes",
        "module_imports",
        "import_edges",
        "package_imports",
        "package_external_imports",
        "component_metrics",
        "package_audit",
        "src.realization_sources",
        "stg.realization_files",
        "_anechoic_import_cache.sources",
        "_anechoic_import_cache.sites",
    ] {
        let sql = format!("SELECT to_json(t)::VARCHAR FROM {table} t ORDER BY 1");
        assert_eq!(rows(&restarted, &sql), rows(&control, &sql), "{table}");
    }
}
