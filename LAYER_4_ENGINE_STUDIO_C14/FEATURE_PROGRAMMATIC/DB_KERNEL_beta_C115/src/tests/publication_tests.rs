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
    let pending = Arc::clone(&state);
    let writer = thread::spawn(move || {
        let _pending = PendingSignal(&pending.pause);
        call(&publish_socket, ROUTE, request, Some("secret"))
    });
    entered_rx
        .recv()
        .expect("publication reached the staged transaction");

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

#[test]
#[ignore = "requires the hash-verified frozen database, staged upload, and edited source"]
fn scoped_rebuilds_retain_unaffected_ids_and_publish_owned_facts() {
    let root = env::temp_dir().join(format!("c115-scope-{}", uuid::Uuid::new_v4().simple()));
    fs::create_dir(&root).unwrap();
    struct Cleanup(std::path::PathBuf);
    impl Drop for Cleanup {
        fn drop(&mut self) {
            let _ = fs::remove_dir_all(&self.0);
        }
    }
    let _cleanup = Cleanup(root.clone());
    let db = root.join("project.duckdb");
    fs::copy(env::var("C115_FROZEN_DB").unwrap(), &db).unwrap();
    let state = fixture_base(INSTANCE, db.to_str().unwrap(), false);
    let socket = start(Arc::clone(&state));
    let rw = |statements| {
        let (status, result) = write(&socket, INSTANCE, statements, Some("secret"));
        assert_eq!(status, 200, "{result}");
    };
    rw(json!([
        {"sql":"CREATE TABLE ops.capture_uploads (generation UUID PRIMARY KEY, part_count BIGINT, submission VARCHAR)", "parameters":[]},
        {"sql":"CREATE TABLE stg.capture_parts (generation UUID, ordinal BIGINT, payload BLOB, PRIMARY KEY (generation, ordinal))", "parameters":[]},
        {"sql":"CREATE TABLE marks (value INTEGER)", "parameters":[]},
        {"sql":"INSERT INTO marks VALUES (1)", "parameters":[]}
    ]));
    let artifact = std::path::PathBuf::from(env::var("C115_REBUILD_ARTIFACT").unwrap());
    let mut header: Value =
        serde_json::from_slice(&fs::read(artifact.join("submission.json")).unwrap()).unwrap();
    header["instance_id"] = json!(INSTANCE);
    let submit = |header: &Value, frames: &[Value]| {
        let generation = uuid::Uuid::new_v4().to_string();
        let stream: String = frames.iter().map(|frame| format!("{frame}\n")).collect();
        let mut statements = vec![json!({
            "sql":"INSERT INTO ops.capture_uploads VALUES (?::UUID, ?, ?)",
            "parameters":[generation, u64::from(!stream.is_empty()), header.to_string()]
        })];
        if !stream.is_empty() {
            statements.push(json!({
                "sql":"INSERT INTO stg.capture_parts VALUES (?::UUID, 0, encode(?))",
                "parameters":[generation, stream]
            }));
        }
        rw(json!(statements));
        generation
    };
    let publish = |generation: &str| {
        call(
            &socket,
            ROUTE,
            json!({"generation":generation}),
            Some("secret"),
        )
    };
    let input = fs::read_to_string(artifact.join("upload-stream.bin")).unwrap();
    let mut facts: Vec<Value> = input
        .lines()
        .map(|line| serde_json::from_str(line).unwrap())
        .collect();
    let mut graph = facts.remove(0);
    graph["result"]["facts"][3] = json!([["package:local:pkg", "C00"]]);
    graph["result"]["facts"][4] = json!(["package:local:pkg"]);
    header["has_capture"] = json!(false);
    header["target"] = json!("realization_graph");

    let interface = |name, arguments| {
        call(&socket, "/database", json!({
            "instance_id":INSTANCE,"operation":"interface_call","args":[name,arguments],"kwargs":{}
        }), None).1
    };
    let initial = interface("workspace_open", json!({"session_id":"publication"}));
    let view_id = initial["result"]["active_view_id"]
        .as_str()
        .unwrap()
        .to_owned();
    assert_eq!(
        interface(
            "view_update",
            json!({"workspace_id":"publication","view_id":view_id,
        "expected_revision":0, "sql":IMPORTS})
        )["result"]["revision"],
        1
    );
    let view_run = interface(
        "view_run",
        json!({"workspace_id":"publication","view_id":view_id}),
    );
    let old_view_query = view_run["result"]["query_id"].as_str().unwrap().to_owned();
    assert_eq!(view_run["result"]["row_count"], 2);
    let import_id = retain(&socket, IMPORTS);
    let atom_id = retain(
        &socket,
        "SELECT \"content.summary\" FROM atoms WHERE reference = 'AN-S-2'",
    );
    let mark_id = retain(&socket, "SELECT value FROM marks");
    let mark_dependent = retain(
        &socket,
        &format!("SELECT value FROM workbench_results.query_{mark_id}"),
    );
    let graph_generation = submit(&header, &[graph]);
    let (status, response) = publish(&graph_generation);
    assert_eq!(status, 200, "{response}");
    let graph_ids = &response["result"]["result_ids"];
    assert_eq!(graph_ids.as_object().unwrap().len(), 2, "{response}");
    let view_fetch = interface(
        "view_fetch",
        json!({
            "workspace_id":"publication","view_id":view_id,"offset":1,"page_size":1,"result_delivery":"inline",
        }),
    );
    assert_eq!(view_fetch["result"]["query_id"], graph_ids[&old_view_query]);
    assert_eq!(view_fetch["result"]["rows"], json!([["pkg/later.py"]]));
    assert_eq!(
        interface(
            "view_get",
            json!({"workspace_id":"publication","view_id":view_id})
        )["result"]["result"]["row_count"],
        3
    );
    let import_id = graph_ids[&import_id].as_str().unwrap();
    assert_eq!(
        operation(&socket, "page", json!([import_id, 1]))["result"]["rows"],
        json!([["pkg/later.py"]])
    );
    assert_eq!(
        operation(&socket, "page", json!([atom_id, 0]))["result"]["rows"],
        json!([["Link"]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT src, dest FROM GRAPH_TABLE(anechoic
        MATCH (s:ImportNode)-[e:TESTS_COMPONENT]->(t:Reference)
        COLUMNS (s.node_key AS src, t.ref AS dest))"
        ),
        json!([["package:local:pkg", "C00"]])
    );
    assert_eq!(
        rows(&socket, "SELECT COUNT(*) FROM main.tested_by_edges"),
        json!([[1]])
    );

    rw(json!([{"sql":"UPDATE marks SET value = 2", "parameters":[]}]));
    header["has_graph"] = json!(false);
    header["graph_epoch"] = json!(1);
    header["target"] = json!(format!("workbench_results.query_{mark_id}"));
    let (status, response) = publish(&submit(&header, &[]));
    assert_eq!(status, 200, "{response}");
    let replacements = &response["result"]["result_ids"];
    assert_eq!(replacements.as_object().unwrap().len(), 2, "{response}");
    for old in [&mark_id, &mark_dependent] {
        assert_eq!(
            operation(&socket, "page", json!([replacements[old], 0]))["result"]["rows"],
            json!([[2]])
        );
    }
    assert_eq!(
        rows(
            &socket,
            "SELECT atom_epoch, graph_epoch FROM ops.c115_rebuild_basis"
        ),
        json!([[1, 1]])
    );

    let changed_file = "_anechoic_test/AN-S-2--relation.md";
    let source = fs::read_to_string(artifact.join("source-after-edit").join(changed_file)).unwrap();
    let new_source = source.replace("\nLink\n", "\nNote\n");
    assert_ne!(source, new_source);
    let changed = {
        let reader = state.readers[0].lock().unwrap();
        reader
            .read_params(
                "SELECT sha256(?), to_base64(encode(?))",
                &[json!(new_source), json!("\n## Summary\n\nNote\n")],
            )
            .unwrap()
    };
    for frame in &mut facts {
        if frame[0] == "atoms" && frame[1]["source_path"] == changed_file {
            frame[1]["_source_sha256"] = changed[0][0].clone();
            frame[1]["_content_bytes"]["@"][1] = changed[0][1].clone();
        }
        if frame[0] == "carrier_hashes" && frame[1][0] == changed_file {
            frame[1][1] = changed[0][0].clone();
        }
    }
    header["target"] = json!("atoms");
    header["has_capture"] = json!(true);
    let generation = submit(&header, &facts);
    let failing = retain(&socket, "SELECT CASE WHEN \"content.summary\" = 'Note'
        THEN error('forced late rollback') ELSE 1 END AS marker FROM atoms WHERE reference = 'AN-S-2'");
    let (status, _) = publish(&generation);
    assert_eq!(status, 400);
    assert_eq!(
        operation(&socket, "page", json!([atom_id, 0]))["result"]["rows"],
        json!([["Link"]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT atom_epoch, graph_epoch FROM ops.c115_rebuild_basis"
        ),
        json!([[1, 1]])
    );
    assert_eq!(
        call(
            &socket,
            "/database",
            json!({
                "instance_id": INSTANCE, "operation":"drop", "args":[failing], "kwargs":{}
            }),
            None
        )
        .1,
        json!({"result":null})
    );

    let (status, response) = publish(&generation);
    assert_eq!(status, 200, "{response}");
    let atom_ids = &response["result"]["result_ids"];
    assert_eq!(atom_ids.as_object().unwrap().len(), 1, "{response}");
    assert_eq!(
        operation(&socket, "page", json!([atom_ids[&atom_id], 0]))["result"]["rows"],
        json!([["Note"]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT atom_epoch, graph_epoch FROM ops.c115_rebuild_basis"
        ),
        json!([[2, 1]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT decode(body) FROM stg.atoms WHERE atom_id = 'AN-S-2'"
        ),
        json!([["\n## Summary\n\nNote\n"]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT sha256 FROM src.atom_carriers WHERE ends_with(relative_path, 'AN-S-2--relation.md')"
        ),
        json!([[changed[0][0]]])
    );
    assert_eq!(
        rows(&socket, "SELECT COUNT(*) FROM internal.native_frontier"),
        json!([[0]])
    );
    assert_eq!(publish(&generation).0, 409);
    let mut graph: Value = serde_json::from_str(input.lines().next().unwrap()).unwrap();
    let capture = &mut graph["result"]["capture"];
    capture["mode"] = json!("addressed");
    capture["coverage"] = json!({"complete":["pkg"],"incomplete":["pkg/seed.py"]});
    capture["actions"] = json!({"replaced":["pkg/seed.py"],"reused":["pkg/__init__.py","pkg/later.py"],"removed":[]});
    capture["hashes_complete"] = json!(false);
    capture["failures"] = json!([{"path":"pkg/seed.py","stage":"read","code":"read_error","diagnostic":"owned test read failure"}]);
    capture["bindings"] = json!({"pkg/pkg__spec_bind.yaml":{
        "owner":"pkg","signature":"stat:owned","sha256":null,"status":"valid",
        "pins":[["implements","AN-S-1",1]]
    }});
    let seed = &mut capture["sources"]["pkg/seed.py"];
    seed["sha256"] = Value::Null;
    seed["source"]["status"] = json!("read_error");
    seed["source"]["error_message"] = json!("owned test read failure");
    graph["result"]["changed"] = json!({"pkg/seed.py":seed["source"]});
    graph["result"]["trace"] =
        json!([[["pkg","pkg/pkg__spec_bind.yaml","implements","AN-S-1",1]],{"pkg":"valid"}]);
    for node in graph["result"]["facts"][0].as_array_mut().unwrap() {
        if node[3] == "pkg/seed.py" {
            node[4] = json!("read_error");
        }
    }

    header["target"] = json!("realization_graph");
    header["has_graph"] = json!(true);
    header["has_capture"] = json!(false);
    header["atom_epoch"] = json!(2);
    let mut incomplete = graph.clone();
    incomplete["result"]["capture"]["sources"]
        .as_object_mut()
        .unwrap()
        .remove("pkg/seed.py");
    incomplete["result"]["capture"]["hashes_complete"] = json!(true);
    incomplete["result"]["capture"]["actions"]["replaced"] = json!([]);
    incomplete["result"]["removed"] = json!(["pkg/seed.py"]);
    incomplete["result"]["facts"][0]
        .as_array_mut()
        .unwrap()
        .retain(|node| node[3] != "pkg/seed.py");
    assert_eq!(publish(&submit(&header, &[incomplete])).0, 400);
    assert_eq!(
        rows(&socket, "SELECT COUNT(*) FROM main.import_read_issues"),
        json!([[0]])
    );
    assert_eq!(
        rows(&socket, "SELECT COUNT(*) FROM stg.realization_bindings"),
        json!([[0]])
    );
    let (status, response) = publish(&submit(&header, &[graph]));
    assert_eq!(status, 200, "{response}");
    assert_eq!(
        rows(
            &socket,
            "SELECT capture_mode, hashes_complete, issue_count FROM ops.realization_source_generation"
        ),
        json!([["addressed", false, 1]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT relative_path, error_message FROM main.import_read_issues"
        ),
        json!([["pkg/seed.py", "owned test read failure"]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT owner_path, pins[1].atom_id FROM stg.realization_bindings"
        ),
        json!([["pkg", "AN-S-1"]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT entry_kind, atom_id FROM main.implementation_rmedo"
        ),
        json!([["implements", "AN-S-1"]])
    );

    header["target"] = json!("atoms");
    header["has_graph"] = json!(false);
    header["has_capture"] = json!(true);
    header["graph_epoch"] = json!(2);
    let mut graph_header = header.clone();
    graph_header["target"] = json!("realization_graph");
    graph_header["has_graph"] = json!(true);
    graph_header["has_capture"] = json!(false);
    let before = rows(&socket, BASIS);
    let rejected = json!({"error":"fixture input drift","capture":{"failures":[
        {"path":"pkg/seed.py","stage":"validation","code":"input_drift","diagnostic":"fixture input drift"}
    ]}});
    let (status, reply) = publish(&submit(&graph_header, &[rejected]));
    assert_eq!(
        (status, reply["error"]["message"].as_str()),
        (400, Some("fixture input drift"))
    );
    assert_eq!(rows(&socket, BASIS), before);
    assert_eq!(
        rows(
            &socket,
            "SELECT code, attempted FROM ops.ingestion_issues_realization ORDER BY code"
        ),
        json!([["input_drift", true], ["read_error", false]])
    );
    let error = json!([
        "discovery_error",
        ["_anechoic_test", "owned discovery failure"]
    ]);
    let before = rows(&socket, BASIS);
    let (status, reply) = publish(&submit(&header, &[error, Value::Null]));
    assert_eq!(
        (status, reply["error"]["message"].as_str()),
        (400, Some("owned discovery failure"))
    );
    assert_eq!(rows(&socket, BASIS), before);
    assert_eq!(
        rows(
            &socket,
            "SELECT code, attempted FROM ops.ingestion_issues_atoms"
        ),
        json!([["discovery_error", true]])
    );

    let new_path = "_anechoic_test/AN-S-3--new.md";
    let model = header["model_pin"][0].as_str().unwrap();
    let absolute = format!(
        "{}/{new_path}",
        std::path::Path::new(model).parent().unwrap().display()
    );
    let body = "\n## Summary\n\nNew fixture Atom\n";
    let carrier = format!(
        "---\nidentity:\n  atom_id: AN-S-3\ncontext:\n  container:\n    component: C00\nstate:\n  status: active\n  version: 1\n---\n{body}"
    );
    let digest_and_body = {
        let reader = state.readers[0].lock().unwrap();
        reader
            .read_params(
                "SELECT sha256(?), to_base64(encode(?))",
                &[json!(carrier), json!(body)],
            )
            .unwrap()
    };
    let mut atom = facts
        .iter()
        .find(|f| f[0] == "atoms" && f[1]["ref"] == "AN-S-2")
        .unwrap()[1]
        .clone();
    let reference = "AN-S-3";
    atom["source_path"] = json!(new_path);
    atom["id"] = json!(reference);
    atom["ref"] = json!(reference);
    atom["_exact_ref"] = json!("AN-S-3@1");
    atom["_source_bytes"] = json!(carrier.len());
    atom["_source_lines"] = json!(carrier.lines().count());
    atom["_source_sha256"] = digest_and_body[0][0].clone();
    atom["_content_bytes"]["@"][1] = digest_and_body[0][1].clone();
    atom["header_json"]["identity"]["atom_id"] = json!(reference);
    atom["header_json"]
        .as_object_mut()
        .unwrap()
        .remove("relations");
    let added_frames = [
        json!(["atoms", atom]),
        json!(["containment", {"source_kind":"Atom","source_ref":reference,"target_kind":"Component",
            "target_ref":"C00","relation_type":"CONTAINED_BY","derived":false}]),
        json!(["versions", [absolute, {"@":["tuple",[1,2,carrier.len(),0,0]]}]]),
        json!(["carrier_hashes", [new_path, digest_and_body[0][0]]]),
    ];
    let metric_sql = "SELECT round(spec_full_kb * 1000)::BIGINT FROM component_metrics WHERE denominator = 'implementation'";
    let old_metric = rows(&socket, metric_sql)[0][0].as_i64().unwrap();
    let mut added = facts.clone();
    let end = added.len() - 1;
    added.splice(end..end, added_frames);
    let (status, response) = publish(&submit(&header, &added));
    assert_eq!(status, 200, "{response}");
    assert_eq!(
        rows(
            &socket,
            "SELECT reference, \"content.summary\" FROM main.atoms WHERE reference = 'AN-S-3'"
        ),
        json!([["AN-S-3", "New fixture Atom"]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT count(*) FROM main.relations WHERE source_ref = 'AN-S-3' OR target_ref = 'AN-S-3'"
        ),
        json!([[2]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT carrier_count FROM ops.source_generations WHERE scope = 'atoms'"
        ),
        json!([[3]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT count(*) FROM ops.ingestion_issues_atoms WHERE attempted"
        ),
        json!([[0]])
    );
    assert_eq!(
        rows(&socket, metric_sql),
        json!([[old_metric + carrier.len() as i64]])
    );
    header["atom_epoch"] = json!(3);
    let (status, response) = publish(&submit(&header, &facts));
    assert_eq!(status, 200, "{response}");
    assert_eq!(
        rows(
            &socket,
            "SELECT count(*) FROM internal.reference WHERE ref = 'AN-S-3'"
        ),
        json!([[0]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT carrier_count FROM ops.source_generations WHERE scope = 'atoms'"
        ),
        json!([[2]])
    );
    assert_eq!(rows(&socket, metric_sql), json!([[old_metric]]));
    let longer_body = "\n## Summary\n\nA longer fixture note\n";
    let longer_carrier = new_source.replace("\nNote\n", "\nA longer fixture note\n");
    let longer = {
        let reader = state.readers[0].lock().unwrap();
        reader
            .read_params(
                "SELECT sha256(?), to_base64(encode(?))",
                &[json!(longer_carrier), json!(longer_body)],
            )
            .unwrap()
    };
    for frame in &mut facts {
        if frame[0] == "atoms" && frame[1]["source_path"] == changed_file {
            frame[1]["_source_sha256"] = longer[0][0].clone();
            frame[1]["_content_bytes"]["@"][1] = longer[0][1].clone();
            frame[1]["_source_bytes"] = json!(longer_carrier.len());
        }
        if frame[0] == "carrier_hashes" && frame[1][0] == changed_file {
            frame[1][1] = longer[0][0].clone();
        }
        if frame[0] == "versions"
            && frame[1][0]
                .as_str()
                .is_some_and(|p| p.ends_with(changed_file))
        {
            frame[1][1]["@"][1][2] = json!(longer_carrier.len());
        }
    }
    header["atom_epoch"] = json!(4);
    let (status, response) = publish(&submit(&header, &facts));
    assert_eq!(status, 200, "{response}");
    assert_eq!(
        rows(
            &socket,
            "SELECT \"content.summary\" FROM atoms WHERE reference = 'AN-S-2'"
        ),
        json!([["A longer fixture note"]])
    );
    assert_eq!(
        rows(&socket, metric_sql),
        json!([[old_metric + (longer_carrier.len() - new_source.len()) as i64]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT count(*) FROM main.relations WHERE source_ref = 'AN-S-2' AND relation_type = 'REFERENCES'"
        ),
        json!([[1]])
    );
}

#[test]
#[ignore = "requires the hash-verified frozen checkpoint and staged capture"]
fn archive_duplicates_and_authored_references_commit_on_owned_copies() {
    let root = env::temp_dir().join(format!("c115-admit-{}", uuid::Uuid::new_v4().simple()));
    fs::create_dir(&root).unwrap();
    struct Cleanup(std::path::PathBuf);
    impl Drop for Cleanup {
        fn drop(&mut self) {
            let _ = fs::remove_dir_all(&self.0);
        }
    }
    let _cleanup = Cleanup(root.clone());
    let db = root.join("project.duckdb");
    fs::copy(env::var("C115_FROZEN_DB").unwrap(), &db).unwrap();
    let state = fixture_base(INSTANCE, db.to_str().unwrap(), false);
    let socket = start(Arc::clone(&state));
    let (status, reply) = write(
        &socket,
        INSTANCE,
        json!([
            {"sql":"CREATE TABLE ops.capture_uploads (generation UUID PRIMARY KEY, part_count BIGINT, submission VARCHAR)", "parameters":[]},
            {"sql":"CREATE TABLE stg.capture_parts (generation UUID, ordinal BIGINT, payload BLOB, PRIMARY KEY (generation, ordinal))", "parameters":[]}
        ]),
        Some("secret"),
    );
    assert_eq!(status, 200, "{reply}");
    let artifact = std::path::PathBuf::from(env::var("C115_REBUILD_ARTIFACT").unwrap());
    let input = fs::read_to_string(artifact.join("upload-stream.bin")).unwrap();
    let mut header: Value =
        serde_json::from_slice(&fs::read(artifact.join("submission.json")).unwrap()).unwrap();
    header["instance_id"] = json!(INSTANCE);
    header["target"] = json!("atoms");
    header["has_graph"] = json!(false);
    let full: Vec<Value> = input
        .lines()
        .skip(1)
        .map(|line| serde_json::from_str(line).unwrap())
        .collect();
    let atom = full
        .iter()
        .find(|f| f[0] == "atoms" && f[1]["id"] == "AN-S-2")
        .unwrap()[1]
        .clone();
    let model_path = std::path::Path::new(header["model_pin"][0].as_str().unwrap())
        .parent()
        .unwrap()
        .to_owned();
    let submit_at = |route: &str, header: &Value, capture: &[Value]| {
        let generation = uuid::Uuid::new_v4().to_string();
        let stream: String = capture.iter().map(|frame| format!("{frame}\n")).collect();
        let (status, response) = write(
            &socket,
            INSTANCE,
            json!([
                {"sql":"INSERT INTO ops.capture_uploads VALUES (?::UUID, 1, ?)", "parameters":[generation, header.to_string()]},
                {"sql":"INSERT INTO stg.capture_parts VALUES (?::UUID, 0, encode(?))", "parameters":[generation, stream]}
            ]),
            Some("secret"),
        );
        assert_eq!(status, 200, "{response}");
        let (status, response) = call(
            &socket,
            route,
            json!({"generation":generation}),
            Some("secret"),
        );
        (generation, status, response)
    };
    let submit = |header: &Value, capture: &[Value]| submit_at(ROUTE, header, capture);
    let capture_row = |path: &str, mut value: Value, source: &str, body: &str| {
        let facts = state.readers[0]
            .lock()
            .unwrap()
            .read_params(
                "SELECT sha256(?), to_base64(encode(?))",
                &[json!(source), json!(body)],
            )
            .unwrap();
        value["source_path"] = json!(path);
        value["_source_sha256"] = facts[0][0].clone();
        value["_source_bytes"] = json!(source.len());
        value["_source_lines"] = json!(source.lines().count());
        value["_content_bytes"]["@"][1] = facts[0][1].clone();
        let version =
            json!(["versions", [model_path.join(path), {"@":["tuple",[1,2,source.len(),0,0]]}]]);
        let digest = json!(["carrier_hashes", [path, facts[0][0]]]);
        let reference = value["ref"].as_str().unwrap();
        let edge = json!({"source_kind":"Atom","source_ref":reference,"target_kind":"Component",
            "target_ref":"C00","relation_type":"CONTAINED_BY","derived":false});
        (value, edge, version, digest)
    };
    let before = rows(&socket, BASIS);
    let mut deferred = full.clone();
    deferred.insert(
        1,
        json!(["deferred_archives", ["_anechoic_test/09_archived"]]),
    );
    let (_, status, response) = submit(&header, &deferred);
    assert_eq!(
        (status, response["error"]["message"].as_str()),
        (400, Some("Atom rebuild requires a complete capture"))
    );
    assert_eq!(rows(&socket, BASIS), before);

    let archive = "_anechoic_test/09_archived/AN-S-2@7--link.md";
    let mut archived = atom.clone();
    archived["status_group"] = json!("Archived");
    archived["version"] = json!(7);
    archived["status"] = json!("archived");
    archived["ref"] = json!("AN-S-2@7");
    archived["_exact_ref"] = json!("AN-S-2@7");
    archived["header_json"]["state"]["version"] = json!(7);
    archived["header_json"]["state"]["status"] = json!("archived");
    let archived_body = "\n## Summary\n\nArchived note\n";
    let archived_source = "---\nidentity:\n  atom_id: AN-S-2\ncontext:\n  container:\n    component: C00\nrelations:\n  REFERENCES: [AN-S-1]\nstate:\n  status: archived\n  version: 7\n---\n\n## Summary\n\nArchived note\n";
    let (archived, edge, version, digest) =
        capture_row(archive, archived, archived_source, archived_body);
    let candidate_archive = json!(["candidates", [archive, {"@":["tuple",[archived,edge]]}]]);
    let delta_archive_version = json!(["versions", [archive, version[1][1]]]);
    let delta_archive_hash = json!(["hashes", digest[1]]);
    let mut with_archive = full.clone();
    with_archive.splice(
        full.len() - 1..full.len() - 1,
        [
            json!(["atoms", archived]),
            json!(["containment", edge]),
            version,
            digest,
        ],
    );
    let metric = "SELECT spec_full_kb, spec_body_lines FROM component_metrics ORDER BY denominator";
    let metrics = rows(&socket, metric);
    let failing = retain(
        &socket,
        "SELECT CASE WHEN EXISTS (SELECT 1 FROM atoms WHERE status_group = 'Archived')
        THEN error('owned Archive rollback') ELSE 1 END AS probe",
    );
    assert_eq!(submit(&header, &with_archive).1, 400);
    assert_eq!(rows(&socket, BASIS), before);
    assert_eq!(
        rows(
            &socket,
            "SELECT count(*) FROM atoms WHERE status_group = 'Archived'"
        ),
        json!([[0]])
    );
    assert_eq!(
        call(
            &socket,
            "/database",
            json!({
                "instance_id":INSTANCE,"operation":"drop","args":[failing],"kwargs":{}
            }),
            None
        )
        .1,
        json!({"result":null})
    );
    let (generation, status, response) = submit(&header, &with_archive);
    assert_eq!(status, 200, "{response}");
    assert_eq!(
        rows(
            &socket,
            "SELECT reference, exact_ref FROM native_references WHERE status_group = 'Archived'"
        ),
        json!([["AN-S-2@7", "AN-S-2@7"]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT generation::VARCHAR, carrier_count, parsed_count FROM ops.source_generations WHERE scope = 'atoms_archive'"
        ),
        json!([[generation, 1, 1]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT target_ref FROM main.relations WHERE source_ref = 'AN-S-2@7' AND relation_type = 'REFERENCES'"
        ),
        json!([["AN-S-1"]])
    );
    assert_eq!(rows(&socket, metric), metrics);

    header["atom_epoch"] = json!(2);
    let original = atom["source_path"].as_str().unwrap();
    let mut edited = atom.clone();
    edited["header_json"]["relations"]["REFERENCES"] = json!(["AN-S-2@7", "AN-S-1", "AN-S-999@1"]);
    let source = fs::read_to_string(artifact.join("source-after-edit").join(original)).unwrap();
    let changed_source = source.replace("[AN-S-1]", "[AN-S-1, AN-S-2@7, AN-S-999@1]");
    assert_ne!(source, changed_source);
    let (edited, _, observed_version, edited_digest) =
        capture_row(original, edited, &changed_source, "\n## Summary\n\nLink\n");
    let mut with_references = with_archive.clone();
    for frame in &mut with_references {
        if frame[0] == "atoms" && frame[1]["source_path"] == original {
            frame[1] = edited.clone();
        }
        if frame[0] == "carrier_hashes" && frame[1][0] == original {
            *frame = edited_digest.clone();
        }
        if frame[0] == "versions" && frame[1][0].as_str().is_some_and(|p| p.ends_with(original)) {
            *frame = observed_version.clone();
        }
    }
    let (_, status, response) = submit(&header, &with_references);
    assert_eq!(status, 200, "{response}");
    assert_eq!(rows(&socket, "SELECT dst_ref FROM GRAPH_TABLE(anechoic
        MATCH (a:Reference)-[e:\"REFERENCES\"]->(b:Reference) COLUMNS (a.ref AS src_ref, b.ref AS dst_ref))
        WHERE src_ref = 'AN-S-2' ORDER BY dst_ref"), json!([["AN-S-1"],["AN-S-2@7"],["AN-S-999@1"]]));
    assert_eq!(
        rows(
            &socket,
            "SELECT json_array_length(\"header.relations\", '$.REFERENCES') FROM atoms WHERE reference = 'AN-S-2'"
        ),
        json!([[3]])
    );

    header["atom_epoch"] = json!(3);
    let (_, status, response) = submit(&header, &full);
    assert_eq!(status, 200, "{response}");
    assert_eq!(
        rows(
            &socket,
            "SELECT count(*) FROM internal.reference WHERE kind='Atom' AND ref IN ('AN-S-2@7', 'AN-S-999@1')"
        ),
        json!([[0]])
    );
    assert_eq!(rows(&socket, metric), metrics);

    header["atom_epoch"] = json!(4);
    let duplicate = "_anechoic_test/other/AN-S-2--duplicate.md";
    let (candidate, edge, version, digest) = capture_row(
        duplicate,
        atom.clone(),
        &source.replace("Link", "Collision"),
        "\n## Summary\n\nCollision\n",
    );
    let original_edge = full
        .iter()
        .find(|f| f[0] == "containment" && f[1]["source_ref"] == "AN-S-2")
        .unwrap()[1]
        .clone();
    let mut collided: Vec<_> = full
        .iter()
        .filter(|frame| {
            !(frame[0] == "atoms" && frame[1]["id"] == "AN-S-2"
                || frame[0] == "containment" && frame[1]["source_ref"] == "AN-S-2")
        })
        .cloned()
        .collect();
    collided.pop();
    collided.extend([
        version,
        digest,
        json!(["rejected_duplicates",[original,{"@":["tuple",[atom,original_edge]]}]]),
        json!(["rejected_duplicates",[duplicate,{"@":["tuple",[candidate,edge]]}]]),
    ]);
    for path in [original, duplicate] {
        collided.push(json!([
            "errors",
            [path, "Duplicate native revision or Current identity"]
        ]));
        for code in ["duplicate_revision", "duplicate_current"] {
            collided.push(json!(["ingestion_issues",{"relative_path":path,"code":code,
                "message":"Duplicate native revision or Current identity","atom_ref":"AN-S-2@1",
                "related_paths":[original,duplicate]}]));
        }
    }
    collided.push(Value::Null);
    let (_, status, response) = submit(&header, &collided);
    assert_eq!(status, 200, "{response}");
    assert_eq!(
        rows(
            &socket,
            "SELECT decode(body), admitted FROM stg.atoms WHERE atom_id = 'AN-S-2' ORDER BY relative_path"
        ),
        json!([
            ["\n## Summary\n\nLink\n", false],
            ["\n## Summary\n\nCollision\n", false]
        ])
    );
    assert_eq!(
        rows(&socket, "SELECT reference FROM atoms ORDER BY reference"),
        json!([["AN-S-1"]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT parsed_count, issue_count FROM ops.source_generations WHERE scope='atoms'"
        ),
        json!([[3, 4]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT code, count(*) FROM ops.ingestion_issues_atoms GROUP BY code ORDER BY code"
        ),
        json!([["duplicate_current", 2], ["duplicate_revision", 2]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT count(*) FROM atom_duplicate_revision_issues"
        ),
        json!([[0]])
    );

    header["atom_epoch"] = json!(5);
    let (_, status, response) = submit(&header, &full);
    assert_eq!(status, 200, "{response}");
    assert_eq!(
        rows(&socket, "SELECT reference FROM atoms ORDER BY reference"),
        json!([["AN-S-1"], ["AN-S-2"]])
    );
    assert_eq!(
        rows(&socket, "SELECT count(*) FROM stg.atoms WHERE NOT admitted"),
        json!([[0]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT count(*) FROM atom_duplicate_revision_issues"
        ),
        json!([[0]])
    );
    assert_eq!(rows(&socket, metric), metrics);
    let manifest_version = full
        .iter()
        .find(|f| {
            f[0] == "versions"
                && f[1][0]
                    .as_str()
                    .is_some_and(|p| p.contains("AN-S-1-PROJECT_MANIFEST"))
        })
        .unwrap();
    let scope = "_anechoic_test/09_archived";
    let (status, response) = write(
        &socket,
        INSTANCE,
        json!([
            {"sql":"UPDATE ops.source_generations SET capture_mode = 'foreground', deferred = ['_anechoic_test/09_archived'] WHERE scope IN ('atoms','atoms_foreground')","parameters":[]},
            {"sql":"DELETE FROM ops.source_generations WHERE scope = 'atoms_archive'","parameters":[]}
        ]),
        Some("secret"),
    );
    assert_eq!(status, 200, "{response}");
    let foreground = rows(
        &socket,
        "SELECT generation::VARCHAR, capture_mode FROM ops.source_generations WHERE scope='atoms_foreground'",
    );
    let retained = retain(&socket, "SELECT count(*) FROM atoms");
    let route = "/database/atom-publication";
    let mut archive_header = json!({"instance_id":INSTANCE,"model_pin":header["model_pin"],
        "epoch":6,"operation":"capture_delta","paths":[scope],"archive":true,"selection":null});
    let delta = [
        json!(["scopes", scope]),
        json!(["addressed", archive]),
        json!([
            "versions",
            [
                "_anechoic_test/AN-S-1-PROJECT_MANIFEST--manifest.md",
                manifest_version[1][1]
            ]
        ]),
        candidate_archive,
        delta_archive_version,
        delta_archive_hash,
        Value::Null,
    ];
    assert_eq!(
        call(
            &socket,
            route,
            json!({"generation":uuid::Uuid::new_v4().to_string()}),
            None
        )
        .0,
        403
    );
    let before_delta = rows(&socket, BASIS);
    let discovery = [
        json!(["discovery_error", [scope, "Owned Archive inventory failed"]]),
        Value::Null,
    ];
    let (_, status, response) = submit_at(route, &archive_header, &discovery);
    assert_eq!(
        (status, response),
        (
            400,
            json!({
                "error":{"code":"value_error","message":"Owned Archive inventory failed"}
            })
        )
    );
    assert_eq!(rows(&socket, BASIS), before_delta);
    assert_eq!(
        rows(
            &socket,
            "SELECT relative_path FROM ops.ingestion_issues_atoms WHERE attempted"
        ),
        json!([[scope]])
    );
    let mut invalid = delta.clone();
    let hash = invalid
        .iter_mut()
        .find(|frame| frame[0] == "hashes")
        .unwrap();
    hash[1][1] = json!("0".repeat(64));
    assert_eq!(submit_at(route, &archive_header, &invalid).1, 400);
    assert_eq!(rows(&socket, BASIS), before_delta);
    assert_eq!(
        rows(
            &socket,
            "SELECT count(*) FROM internal.reference WHERE ref = 'AN-S-2@7'"
        ),
        json!([[0]])
    );
    let (generation, status, response) = submit_at(route, &archive_header, &delta);
    assert_eq!(status, 200, "{response}");
    assert_eq!(response, json!({"result":{"accepted":true,"epoch":7}}));
    assert_eq!(
        rows(
            &socket,
            "SELECT generation::VARCHAR, capture_mode, parsed_count, coverage, deferred FROM ops.source_generations WHERE scope='atoms_archive'"
        ),
        json!([[generation, "archive", 1, [scope], []]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT deferred FROM ops.source_generations WHERE scope='atoms'"
        ),
        json!([[[]]])
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT generation::VARCHAR, capture_mode FROM ops.source_generations WHERE scope='atoms_foreground'"
        ),
        foreground
    );
    assert_eq!(
        rows(
            &socket,
            "SELECT count(*) FROM ops.ingestion_issues_atoms WHERE attempted"
        ),
        json!([[0]])
    );
    assert_eq!(rows(&socket, "SELECT count(*) FROM atoms"), json!([[3]]));
    assert_eq!(
        operation(&socket, "page", json!([retained, 0]))["result"]["rows"],
        json!([[2]])
    );
    assert_eq!(submit_at(route, &archive_header, &delta).1, 409);
    archive_header["epoch"] = json!(7);
    let (_, status, response) = submit_at(route, &archive_header, &delta);
    assert_eq!(status, 409, "{response}");
    assert_eq!(
        response["error"]["message"],
        "Archive publication scope has changed"
    );
    let manifest = "_anechoic_test/AN-S-1-PROJECT_MANIFEST--manifest.md";
    let witness = json!(["versions", [manifest, manifest_version[1][1]]]);
    let delta_header = |epoch, path| {
        json!({"instance_id":INSTANCE,"model_pin":header["model_pin"],
        "epoch":epoch,"operation":"capture_delta","paths":[path],"archive":false,"selection":null})
    };
    let new_version = observed_version[1][1].clone();
    let rejection = |code, text| {
        [
            json!(["scopes", original]),
            json!(["addressed", original]),
            witness.clone(),
            json!(["errors", [original, text]]),
            json!(["issues", {"relative_path":original,"code":code,"message":text,"atom_ref":null,"related_paths":[]}]),
            Value::Null,
        ]
    };
    let parse = rejection("parse_error", "Owned invalid header");
    let (_, status, reply) = submit_at(route, &delta_header(7, original), &parse);
    assert_eq!(status, 200, "{reply}");
    assert_eq!(
        rows(
            &socket,
            "SELECT code, stage FROM ops.ingestion_issues_atoms ORDER BY ordinal"
        ),
        json!([["parse_error", "parse"]])
    );
    assert_eq!(
        rows(&socket, "SELECT reference FROM atoms ORDER BY reference"),
        json!([["AN-S-1"], ["AN-S-2@7"]])
    );
    let read = rejection("read_error", "Owned unreadable carrier");
    let (_, status, reply) = submit_at(route, &delta_header(8, original), &read);
    assert_eq!(status, 200, "{reply}");
    let read_proof =
        format!("SELECT read_error FROM src.atom_carriers WHERE relative_path='{original}'");
    assert_eq!(
        rows(&socket, &read_proof),
        json!([["Owned unreadable carrier"]])
    );
    let recover = [
        json!(["scopes", original]),
        json!(["addressed", original]),
        witness.clone(),
        json!(["candidates", [original, {"@":["tuple",[edited,original_edge]]}]]),
        json!(["hashes", edited_digest[1]]),
        json!(["versions", [original, new_version]]),
        Value::Null,
    ];
    let (_, status, reply) = submit_at(route, &delta_header(9, original), &recover);
    assert_eq!(status, 200, "{reply}");
    assert_eq!(
        rows(&socket, "SELECT count(*) FROM ops.ingestion_issues_atoms"),
        json!([[0]])
    );
    assert_eq!(rows(&socket, "SELECT count(*) FROM atoms"), json!([[3]]));
    let duplicate_capture = [
        json!(["scopes", duplicate]),
        json!(["addressed", duplicate]),
        witness.clone(),
        json!(["candidates", [duplicate, {"@":["tuple",[candidate,edge]]}]]),
        json!(["hashes", [duplicate, candidate["_source_sha256"]]]),
        json!(["versions", [duplicate, {"@":["tuple",[1,2,candidate["_source_bytes"],0,0]]}]]),
        Value::Null,
    ];
    let (_, status, reply) = submit_at(route, &delta_header(10, duplicate), &duplicate_capture);
    assert_eq!(status, 200, "{reply}");
    assert_eq!(
        rows(&socket, "SELECT count(*) FROM stg.atoms WHERE NOT admitted"),
        json!([[2]])
    );
    let mut recovered = recover[..recover.len() - 1].to_vec();
    recovered.extend([
        json!(["scopes", duplicate]),
        json!(["addressed", duplicate]),
        json!(["removed", duplicate]),
        Value::Null,
    ]);
    let mut recovery_header = delta_header(11, original);
    recovery_header["paths"] = json!([original, duplicate]);
    let (_, status, reply) = submit_at(route, &recovery_header, &recovered);
    assert_eq!(status, 200, "{reply}");
    assert_eq!(
        rows(&socket, "SELECT count(*) FROM stg.atoms WHERE NOT admitted"),
        json!([[0]])
    );
    assert_eq!(
        rows(&socket, "SELECT count(*) FROM ops.ingestion_issues_atoms"),
        json!([[0]])
    );
    assert_eq!(rows(&socket, "SELECT count(*) FROM atoms"), json!([[3]]));
}

#[test]
#[ignore = "requires the hash-verified cold startup checkpoint and upload"]
fn failed_startup_rolls_back_cold_schema_before_retry() {
    let packet = std::path::PathBuf::from(env::var("C115_ATOM_STARTUP_PACKET").unwrap());
    let manifest: Value =
        serde_json::from_slice(&fs::read(packet.join("manifest.json")).unwrap()).unwrap();
    let instance = manifest["instance_id"].as_str().unwrap();
    let startup = &manifest["startup"];
    let root = env::temp_dir().join(format!("c115-start-{}", uuid::Uuid::new_v4().simple()));
    fs::create_dir(&root).unwrap();
    let db = root.join("project.duckdb");
    fs::copy(
        packet.join(startup["before_database"].as_str().unwrap()),
        &db,
    )
    .unwrap();
    let state = fixture_base(instance, db.to_str().unwrap(), false);
    let socket = start(Arc::clone(&state));
    let stream = fs::read_to_string(packet.join(startup["stream"].as_str().unwrap())).unwrap();
    let (atoms, graph) = stream.split_once("\nnull\n").unwrap();
    let mut graph: Value = serde_json::from_str(graph).unwrap();
    // Fail after the Atom and schema writes, during Realization publication.
    graph["result"]["facts"][4] = json!(["missing package"]);
    let broken = format!("{atoms}\nnull\n{graph}\n");
    let submission =
        fs::read_to_string(packet.join(startup["submission"].as_str().unwrap())).unwrap();
    let failed_generation = uuid::Uuid::new_v4().to_string();
    let route = "/database/startup-publication";
    assert_eq!(write(&socket, instance, json!([
        {"sql":"INSERT INTO ops.capture_uploads VALUES (?::UUID, 1, ?)", "parameters":[failed_generation, submission.trim_end()]},
        {"sql":"INSERT INTO stg.capture_parts VALUES (?::UUID, 0, encode(?))", "parameters":[failed_generation, broken]}
    ]), Some("secret")).0, 200);
    state.await_startup.store(true, Ordering::Release);
    let (status, reply) = call(
        &socket,
        route,
        json!({"generation":failed_generation}),
        Some("secret"),
    );
    assert_eq!(
        (status, reply),
        (
            400,
            json!({"error":{"code":"value_error","message":"Test package has no captured package node"}})
        )
    );
    assert_eq!(read(&socket, instance, "SELECT 1").0, 503);
    let reader = state.readers[0].lock().unwrap();
    assert_eq!(reader.read("SELECT table_name FROM information_schema.tables
     WHERE table_catalog=current_database() AND table_name IN
     ('atoms', 'source_generations', 'c115_rebuild_basis', 'realization_sources', '__duckpgq_internal', 'c115_model_pin')").unwrap(), Vec::<Vec<Value>>::new());
    drop(reader);
    let (status, reply) = call(
        &socket,
        route,
        json!({"generation":startup["generation"]}),
        Some("secret"),
    );
    assert_eq!((status, reply), (200, json!({"result":{"accepted":true}})));
    assert_eq!(
        read(&socket, instance, "SELECT count(*) FROM atoms"),
        (200, json!({"result":{"rows":[[2]]}}))
    );
    drop(socket);
    drop(state);
    fs::remove_dir_all(root).unwrap();
}

#[test]
fn typed_rebuild_keeps_committed_pages_visible_until_result_remap() {
    let project = tempfile::tempdir().unwrap();
    let socket_dir = project.path();
    let binding: typed_publication::Binding = serde_json::from_value(json!({
        "kernel":"C115", "socket":socket_dir.join("s"),
        "selection":{
            "root":"/project", "control_root":"/project/_control", "control_relative":"_control",
            "instance_id":"rebuild-test", "project_name":"Example", "project_prefix":"AN",
            "manifest_path":"/project/_control/manifest.md", "manifest_ref":"AN-S-1@1",
            "manifest_sha256":"a".repeat(64), "host_root":null, "structure_snapshot":"/project/structure.json",
        },
        "model_pin":["/project/model", "b".repeat(64), "c".repeat(64)],
        "structure_sha256":"d".repeat(64),
        "status_domains":{"C":["active"],"P":["active"],"S":["active"],"T":["active"]},
    })).unwrap();
    let state = fixture("rebuild-test");
    {
        let conn = state.writer.lock().unwrap();
        conn.exec(
            "CREATE SCHEMA ontology; CREATE SCHEMA ops;
            CREATE TABLE ontology.applicable_model(id VARCHAR);
            INSERT INTO ontology.applicable_model VALUES ('committed');
            CREATE TABLE ops.c115_rebuild_basis(atom_epoch BIGINT, graph_epoch BIGINT);
            INSERT INTO ops.c115_rebuild_basis VALUES (1, 0)",
        )
        .unwrap();
    }
    let query = |op, args| {
        serde_json::to_vec(&json!({
            "instance_id":"rebuild-test", "operation":op, "args":args,
            "kwargs":{"result_delivery":"inline"},
        }))
        .unwrap()
    };
    let run = results::operation(&state, &query("run", json!(["SELECT i FROM data"])));
    let old = run["result"]["query_id"].as_str().unwrap().to_owned();
    let (status, receipt) = typed_publication::rebuild_basis(
        &state,
        &binding,
        br#"{"instance_id":"rebuild-test","target":"workbench_results"}"#,
    );
    assert_eq!(status, 200, "{receipt}");
    let generation = uuid::Uuid::new_v4().to_string();
    let call = |action, payload| {
        typed_publication::handle(
            &state,
            &binding,
            typed_publication::Operation::Rebuild,
            action,
            &serde_json::to_vec(&payload).unwrap(),
        )
    };
    let (status, receipt) = call(
        typed_publication::Action::Seal,
        json!({
            "instance_id":"rebuild-test", "generation":generation, "part_count":0, "byte_count":0,
            "stream_sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            "submission":{"basis":receipt["result"]["basis"]},
        }),
    );
    assert_eq!(status, 200, "{receipt}");
    let (entered, staged) = mpsc::channel();
    let (release, finish) = mpsc::channel();
    *state.pause.lock().unwrap() = Some((entered, finish));
    thread::scope(|scope| {
        let release = release;
        let committing = scope.spawn(|| {
            let _pending = PendingSignal(&state.pause);
            call(
                typed_publication::Action::Commit,
                json!({
                    "instance_id":"rebuild-test", "generation":generation,
                }),
            )
        });
        staged
            .recv()
            .expect("typed publication reached the staged transaction");
        let page = results::operation(&state, &query("page", json!([old, 0])));
        release.send(()).unwrap();
        let (status, receipt) = committing.join().unwrap();
        assert_eq!(page["result"]["rows"], json!([[1]]));
        assert_eq!(status, 200, "{receipt}");
        let new = &receipt["result"]["result_ids"][&old];
        assert_ne!(new, &json!(old));
        let page = results::operation(&state, &query("page", json!([new, 0])));
        assert_eq!(page["result"]["rows"], json!([[1]]));
    });
}

#[test]
fn expanded_all_stage_pins_live_basis_and_releases_shared_reservation() {
    use typed_publication::{Action, ExpandedLimits, Operation};
    let project = tempfile::tempdir().unwrap();
    let instance = "expanded-all-test";
    let binding: typed_publication::Binding = serde_json::from_value(json!({
        "kernel":"C115", "socket":project.path().join("s"),
        "selection":{
            "root":"/project", "control_root":"/project/_control", "control_relative":"_control",
            "instance_id":instance, "project_name":"Example", "project_prefix":"AN",
            "manifest_path":"/project/_control/manifest.md", "manifest_ref":"AN-S-1@1",
            "manifest_sha256":"a".repeat(64), "host_root":null, "structure_snapshot":"/project/structure.json",
        },
        "model_pin":["/project/model", "b".repeat(64), "c".repeat(64)],
        "structure_sha256":"d".repeat(64), "realization_options":{},
        "status_domains":{"C":["active"],"P":["active"],"S":["active"],"T":["active"]},
    })).unwrap();
    // Exercise the policy with the smallest expansion; send a few bytes.
    let limits = ExpandedLimits {
        max_bytes: (512 << 20) + 1,
        decoded_graph_bytes: 100,
    };
    let state = fixture_with_limits(instance, ":memory:", true, Some(limits));
    {
        let conn = state.writer.lock().unwrap();
        conn.exec(
            "CREATE SCHEMA ontology; CREATE SCHEMA ops; CREATE SCHEMA src; CREATE SCHEMA stg;
            CREATE TABLE ontology.applicable_model(id VARCHAR);
            INSERT INTO ontology.applicable_model VALUES ('committed');
            CREATE TABLE ops.c115_rebuild_basis(atom_epoch BIGINT, graph_epoch BIGINT);
            INSERT INTO ops.c115_rebuild_basis VALUES (1, 0);
            CREATE TABLE src.realization_sources(relative_path VARCHAR, sha256 VARCHAR, signature VARCHAR);
            CREATE TABLE stg.realization_files(relative_path VARCHAR, language VARCHAR, status VARCHAR,
                error_message VARCHAR, imports VARCHAR[], forwarded VARCHAR[], named_uses VARCHAR[])",
        )
        .unwrap();
    }
    let basis = |target: &str| {
        let (status, reply) = typed_publication::rebuild_basis(
            &state,
            &binding,
            &serde_json::to_vec(&json!({"instance_id":instance,"target":target})).unwrap(),
        );
        assert_eq!(status, 200, "{reply}");
        reply["result"].clone()
    };
    assert!(basis("workbench_results").get("upload_allowance").is_none());
    let reply = basis("main.all");
    let offer = &reply["upload_allowance"];
    assert_eq!(offer["graph_encoding"], "chunked_base64_v1");
    assert_eq!(offer["part_bytes"], 65536);
    assert_eq!(offer["max_parts"], 8193);
    assert!(reply["basis"].get("upload_allowance").is_none());
    let witness = json!({"target":"main.all","basis_sha256":offer["basis_sha256"]});
    let expanded = uuid::Uuid::new_v4().to_string();
    let ordinary = uuid::Uuid::new_v4().to_string();
    let stage = |id: &str, allowance: Option<&Value>| {
        let mut request =
            json!({"instance_id":instance,"generation":id,"ordinal":0,"payload":[17]});
        if let Some(allowance) = allowance {
            request["allowance"] = allowance.clone();
        }
        request
    };
    let call = |operation, action, payload| {
        typed_publication::handle(
            &state,
            &binding,
            operation,
            action,
            &serde_json::to_vec(&payload).unwrap(),
        )
        .0
    };
    let rebuild_stage = |request| call(Operation::Rebuild, Action::Stage, request);
    let discard = |id: &str| {
        call(
            Operation::Rebuild,
            Action::Discard,
            json!({"instance_id":instance,"generation":id}),
        )
    };
    assert_eq!(rebuild_stage(stage(&ordinary, None)), 200);
    assert_eq!(rebuild_stage(stage(&expanded, Some(&witness))), 409);
    assert_eq!(discard(&ordinary), 200);
    assert_eq!(rebuild_stage(stage(&expanded, Some(&witness))), 200);
    assert_eq!(rebuild_stage(stage(&ordinary, None)), 409);
    assert_eq!(rebuild_stage(stage(&expanded, None)), 409);
    assert_eq!(
        call(Operation::Atom, Action::Stage, stage(&expanded, None),),
        403
    );
    let mut wrong_instance = stage(&expanded, Some(&witness));
    wrong_instance["instance_id"] = json!("another-project");
    assert_eq!(rebuild_stage(wrong_instance), 403);

    state
        .writer
        .lock()
        .unwrap()
        .exec("UPDATE ops.c115_rebuild_basis SET graph_epoch = 1")
        .unwrap();
    assert_eq!(rebuild_stage(stage(&expanded, Some(&witness))), 200);
    assert_eq!(
        call(
            Operation::Rebuild,
            Action::Seal,
            json!({
                "instance_id":instance,"generation":expanded,"part_count":1,"byte_count":1,
                "stream_sha256":"0".repeat(64),"fact_prefix":true,"submission":{"basis":reply["basis"]},
            }),
        ),
        409
    );
    assert_eq!(discard(&expanded), 409);
    assert_eq!(rebuild_stage(stage(&ordinary, Some(&witness))), 409);

    let new_reply = basis("main.all");
    assert_ne!(
        offer["basis_sha256"],
        new_reply["upload_allowance"]["basis_sha256"]
    );
    let new_witness = json!({
        "target":"main.all","basis_sha256":new_reply["upload_allowance"]["basis_sha256"],
    });
    assert_eq!(rebuild_stage(stage(&expanded, Some(&new_witness))), 200);
    assert_eq!(
        call(
            Operation::Rebuild,
            Action::Seal,
            json!({
                "instance_id":"another-project","generation":expanded,"part_count":1,"byte_count":1,
                "stream_sha256":"0".repeat(64),"fact_prefix":true,"submission":{"basis":new_reply["basis"]},
            }),
        ),
        403
    );
    assert_eq!(rebuild_stage(stage(&ordinary, None)), 409);
    assert_eq!(
        call(
            Operation::Rebuild,
            Action::Seal,
            json!({
                "instance_id":instance,"generation":expanded,"part_count":1,"byte_count":1,
                "stream_sha256":"0".repeat(64),"fact_prefix":true,"submission":{"basis":new_reply["basis"]},
            }),
        ),
        400
    );
    // A framed producer error is a typed seal refusal with no projection.
    use base64::{Engine, engine::general_purpose::STANDARD};
    use sha2::{Digest, Sha256};
    let graph_failure = b"{\"error\":\"producer failed\"}\n";
    let failure_wire = [
        json!(["publication_facts", {
            "watcher":"snapshot", "live_runs":true,"runtime_diagnostics":true,"audit_roles":[]
        }]),
        json!(["publication_facts_end", null]),
        json!(["graph_chunk", {"ordinal":0,"data":STANDARD.encode(graph_failure)}]),
        json!(["graph_end", {
            "chunk_count":1, "byte_count":graph_failure.len(),
            "sha256":format!("{:x}", Sha256::digest(graph_failure)),
        }]),
    ]
    .map(|frame| format!("{frame}\n"))
    .concat();
    let mut request = stage(&expanded, Some(&new_witness));
    request["payload"] = json!(failure_wire.as_bytes());
    assert_eq!(rebuild_stage(request), 200);
    let seal = json!({
        "instance_id":instance,"generation":expanded,"part_count":1,"byte_count":failure_wire.len(),
        "stream_sha256":format!("{:x}", Sha256::digest(failure_wire.as_bytes())),
        "fact_prefix":true,"submission":{"basis":new_reply["basis"]},
    });
    let (status, refusal) = typed_publication::handle(
        &state,
        &binding,
        Operation::Rebuild,
        Action::Seal,
        &serde_json::to_vec(&seal).unwrap(),
    );
    assert_eq!(status, 400, "{refusal}");
    assert!(
        refusal["error"]["message"]
            .as_str()
            .unwrap()
            .contains("Expected fragmented Graph success")
    );
    assert_eq!(discard(&expanded), 409);
    assert_eq!(basis("main.all")["basis"], new_reply["basis"]);

    assert_eq!(rebuild_stage(stage(&ordinary, None)), 200);
    assert_eq!(discard(&ordinary), 200);
}

#[test]
#[ignore = "requires the hash-verified typed startup specimen"]
fn expanded_all_rolls_back_late_result_failure_and_retries_atomically() {
    use base64::{Engine, engine::general_purpose::STANDARD};
    use sha2::{Digest, Sha256};
    use typed_publication::{Action, ExpandedLimits, Operation};

    let project = tempfile::tempdir().unwrap();
    let specimen = std::path::PathBuf::from(env::var("C115_TYPED_SPECIMEN").unwrap());
    let receipt = fs::read(specimen.join("sha256.txt")).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&receipt)),
        env::var("C115_TYPED_SHA256").unwrap()
    );
    let read_input = |name: &str| {
        let bytes = fs::read(specimen.join(name)).unwrap();
        let row = format!("{:x}  {name}", Sha256::digest(&bytes));
        assert!(
            std::str::from_utf8(&receipt)
                .unwrap()
                .lines()
                .any(|line| line == row)
        );
        bytes
    };
    let capture: Value = serde_json::from_slice(&read_input("bound-submission.json")).unwrap();
    let catalog: Value = serde_json::from_slice(&read_input("catalog.json")).unwrap();
    let atoms = read_input("stream.jsonl");
    let header: Value =
        serde_json::from_slice(atoms.split(|byte| *byte == b'\n').next().unwrap()).unwrap();
    let instance = capture["instance_id"].as_str().unwrap();
    let binding: typed_publication::Binding = serde_json::from_value(json!({
        "kernel":"C115", "socket":project.path().join("s"),
        "selection":capture["selection"], "model_pin":capture["model_pin"],
        "structure_sha256":format!("{:x}", Sha256::digest(catalog["structure"].as_str().unwrap().as_bytes())),
        "realization_options":{}, "status_domains":header[1],
    })).unwrap();
    let state = fixture_with_limits(
        instance,
        ":memory:",
        false,
        Some(ExpandedLimits {
            max_bytes: (512 << 20) + 1,
            decoded_graph_bytes: 2 * 1024 * 1024,
        }),
    );
    state.await_startup.store(true, Ordering::Release);

    let call = |operation, action, payload| {
        typed_publication::handle(
            &state,
            &binding,
            operation,
            action,
            &serde_json::to_vec(&payload).unwrap(),
        )
    };
    let operation = |op: &str, args| {
        results::operation(&state, &serde_json::to_vec(&json!({
        "instance_id":instance,"operation":op,"args":args,
                    "kwargs":if op == "drop" { json!({}) } else { json!({"result_delivery":"inline"}) },
    })).unwrap())
    };
    let basis = || {
        let (status, payload) = typed_publication::rebuild_basis(
            &state,
            &binding,
            &serde_json::to_vec(&json!({"instance_id":instance,"target":"all"})).unwrap(),
        );
        assert_eq!(status, 200, "{payload}");
        payload["result"].clone()
    };
    let upload = |operation, submission: Value, bytes: &[u8], offer: Option<&Value>| {
        let generation = uuid::Uuid::new_v4().to_string();
        let mut count = 0;
        for (ordinal, bytes) in bytes.chunks(65536).enumerate() {
            let mut body = json!({
                "instance_id":instance,"generation":generation,"ordinal":ordinal,"payload":bytes,
            });
            if ordinal == 0
                && let Some(offer) = offer
            {
                body["allowance"] = json!({"target":"all","basis_sha256":offer["basis_sha256"]});
            }
            let (status, payload) = call(operation, Action::Stage, body);
            assert_eq!(status, 200, "{payload}");
            count += 1;
        }
        let (status, payload) = call(
            operation,
            Action::Seal,
            json!({
                "instance_id":instance,"generation":generation,"part_count":count,"byte_count":bytes.len(),
                "stream_sha256":format!("{:x}", Sha256::digest(bytes)),
                "fact_prefix":true,"submission":submission,
            }),
        );
        assert_eq!(status, 200, "{payload}");
        call(
            operation,
            Action::Commit,
            json!({"instance_id":instance,"generation":generation}),
        )
    };
    let facts = |all| {
        [
            json!(["publication_facts", {
                "watcher":"snapshot","live_runs":all,"runtime_diagnostics":all,"audit_roles":[]
            }]),
            json!(["publication_facts_end", null]),
        ]
        .map(|frame| format!("{frame}\n"))
        .concat()
        .into_bytes()
    };
    let mut startup = facts(false);
    startup.extend_from_slice(&atoms);
    let (status, payload) = upload(
        Operation::Startup,
        json!({"capture":capture,"catalog":catalog}),
        &startup,
        None,
    );
    assert_eq!(status, 200, "{payload}");

    let risky = operation(
        "run",
        json!(["
        SELECT CASE WHEN EXISTS (SELECT 1 FROM import_nodes WHERE relative_path = 'expanded_package')
        THEN error('framed late rollback') ELSE 1 END
    "]),
    );
    let risky_id = risky["result"]["query_id"].as_str().unwrap();
    let scalar = operation("run", json!(["SELECT count(*) FROM import_nodes"]));
    let scalar_id = scalar["result"]["query_id"].as_str().unwrap();
    let original = basis();
    let graph = json!({"result":{
        "capture":{"mode":"full","coverage":{"complete":["."],"incomplete":[]},
                   "actions":{"replaced":[],"reused":[],"removed":[]},"failures":[],
                   "bindings":{},"sources":{},"hashes_complete":true},
        "changed":{},"removed":[],"facts":[[["pkg","package",null,"expanded_package",null,null]],[],[],[],[]],
        "boundaries":[[],[],[]],"call_sites":[],"trace":[[],{}],"measurements":{}
    }});
    let graph = format!("{graph}\n");
    let mut stream = facts(true);
    for frame in [
        json!(["graph_chunk", {"ordinal":0,"data":STANDARD.encode(graph.as_bytes())}]),
        json!(["graph_end", {"chunk_count":1,"byte_count":graph.len(),
            "sha256":format!("{:x}", Sha256::digest(graph.as_bytes()))}]),
    ] {
        stream.extend_from_slice(format!("{frame}\n").as_bytes());
    }
    stream.extend_from_slice(&atoms);
    let rebuild = || {
        upload(
            Operation::Rebuild,
            json!({"basis":original["basis"]}),
            &stream,
            Some(&original["upload_allowance"]),
        )
    };

    let (status, payload) = rebuild();
    assert_eq!(status, 400, "{payload}");
    assert_eq!(payload["error"]["code"], "value_error", "{payload}");
    assert_eq!(basis(), original);
    assert_eq!(
        operation("page", json!([risky_id, 0]))["result"]["rows"],
        json!([[1]])
    );
    assert_eq!(
        operation("page", json!([scalar_id, 0]))["result"]["rows"],
        json!([[0]])
    );
    let dropped = operation("drop", json!([risky_id]));
    assert!(dropped.get("error").is_none(), "{dropped}");

    let (status, payload) = rebuild();
    assert_eq!(status, 200, "{payload}");
    let id = payload["result"]["result_ids"][scalar_id].as_str().unwrap();
    assert_eq!(
        operation("page", json!([id, 0]))["result"]["rows"],
        json!([[1]])
    );
    let applied = basis();
    assert_eq!(
        applied["basis"]["atom_epoch"].as_u64(),
        original["basis"]["atom_epoch"]
            .as_u64()
            .map(|value| value + 1)
    );
    assert_eq!(
        applied["basis"]["graph_epoch"].as_u64(),
        original["basis"]["graph_epoch"]
            .as_u64()
            .map(|value| value + 1)
    );
}
