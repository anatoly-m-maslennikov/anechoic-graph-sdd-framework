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
