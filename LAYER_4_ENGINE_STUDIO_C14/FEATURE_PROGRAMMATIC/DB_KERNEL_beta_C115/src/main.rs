mod admission;
mod atom_capture;
mod catalog;
mod database;
mod delivery;
mod diagnostic;
mod grid;
mod multi_database;
mod output;
mod publication;
mod realization_capture;
mod results;
mod saved;
mod toon;
mod typed_publication;
mod values;
mod workspace;

unsafe extern "C" {
    fn getuid() -> u32;
}
use database::{Connection, Database};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{
    env, fs,
    io::{Read, Write},
    os::unix::{
        fs::{MetadataExt, PermissionsExt},
        net::{UnixListener, UnixStream},
    },
    path::Path,
    sync::{
        Arc, Mutex,
        atomic::{AtomicUsize, Ordering},
    },
    thread,
    time::Duration,
};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct SqlStatement {
    sql: String,
    parameters: Vec<Value>,
}
struct State {
    writer: Mutex<Connection>,
    query_only: bool,
    readers: Vec<Mutex<Connection>>,
    next: AtomicUsize,
    await_startup: std::sync::atomic::AtomicBool,
    active: AtomicUsize,
    instance: String,
    fixture_directory: Option<std::path::PathBuf>,
    result_ttl: Duration,
    admission: admission::Admission,
    uploads: Mutex<typed_publication::Uploads>,
    expanded_all: Option<typed_publication::ExpandedLimits>,
    _database: Database,
    _generation_database: Option<Database>,
    publication: std::sync::RwLock<()>,
    unsaved_run: std::sync::RwLock<()>,
    // A completed unsaved Run may enqueue while an Atom writer has the writer mutex.
    // Query-log rebuild closes Run admission before waiting for these enqueues.
    run_log: std::sync::RwLock<()>,
    results: Mutex<std::collections::HashMap<String, results::Retained>>,
    workspaces: Mutex<workspace::WorkspaceResults>,
    log_tx: std::sync::mpsc::SyncSender<LogEvent>,
    #[cfg(test)]
    pause: Mutex<Option<(std::sync::mpsc::Sender<()>, std::sync::mpsc::Receiver<()>)>>,
    #[cfg(test)]
    read_barrier: Mutex<Option<Arc<std::sync::Barrier>>>,
    #[cfg(test)]
    writer_lock_probe: Mutex<Option<std::sync::mpsc::Sender<bool>>>,
}
impl State {
    fn read_snapshot<T>(
        &self,
        read: impl FnOnce(&Connection) -> database::Result<T>,
    ) -> database::Result<T> {
        let idx = self.next.fetch_add(1, Ordering::Relaxed) % self.readers.len();
        let conn = self.readers[idx].lock().map_err(|_| "Reader unavailable")?;
        conn.transaction(|| read(&conn))
    }
}

type LogRecord = (String, Option<&'static str>, Option<u64>, Option<u64>);

enum LogEvent {
    Attempt(LogRecord),
    Fence(std::sync::mpsc::Sender<bool>),
}

impl State {
    pub(crate) fn log_attempt(&self, record: LogRecord) {
        let _ = self.log_tx.send(LogEvent::Attempt(record));
    }
}

fn flush_query_attempts(log_tx: &std::sync::mpsc::SyncSender<LogEvent>) -> bool {
    let (sender, receiver) = std::sync::mpsc::channel();
    log_tx.send(LogEvent::Fence(sender)).is_ok() && receiver.recv() == Ok(true)
}

fn start_logging(state: &Arc<State>, receiver: std::sync::mpsc::Receiver<LogEvent>) {
    let weak = Arc::downgrade(state);
    thread::spawn(move || {
        let mut healthy = true;
        for event in receiver {
            let (sql, error, rows, columns) = match event {
                LogEvent::Attempt(record) => record,
                LogEvent::Fence(sender) => {
                    let _ = sender.send(healthy);
                    continue;
                }
            };
            let Some(state) = weak.upgrade() else {
                break;
            };
            let statement = SqlStatement {
                sql: "INSERT INTO query_log_records VALUES (?, current_timestamp, ?, ?, ?, ?, ?)"
                    .into(),
                parameters: vec![
                    json!(uuid::Uuid::now_v7().to_string()),
                    json!(sql),
                    json!(if error.is_some() { "failed" } else { "success" }),
                    json!(error),
                    json!(rows),
                    json!(columns),
                ],
            };
            healthy &= state
                .writer
                .lock()
                .is_ok_and(|conn| conn.write(&[statement], || {}).is_ok());
        }
    });
}
fn route(
    state: &State,
    path: &str,
    caller: Option<&str>,
    authorization: Option<&str>,
    body: &[u8],
) -> (u16, Value) {
    if !state.query_only
        || !matches!(
            path,
            "/database" | "/database/lifecycle-catalog" | "/database/lifecycle-atom-path"
        )
        || !state.admission.permits(path, caller, authorization, body)
    {
        return (
            403,
            json!({"error":{"code":"database_grant_denied","message":"Database grant denied"}}),
        );
    }
    match path {
        "/database" => (200, results::operation(state, body)),
        "/database/lifecycle-catalog" => typed_publication::catalog(state, body),
        "/database/lifecycle-atom-path" => typed_publication::find_atom_path(state, body),
        _ => unreachable!(),
    }
}
fn serve(mut stream: UnixStream, state: Arc<State>) {
    let mut bytes = Vec::new();
    let mut buf = [0; 8192];
    let mut query_event = None;
    let response = (|| {
        let (end, path, caller, auth, length) = loop {
            if bytes.len() > 16384 {
                return None;
            }
            let n = stream.read(&mut buf).ok()?;
            if n == 0 {
                return None;
            }
            bytes.extend_from_slice(&buf[..n]);
            let mut headers = [httparse::EMPTY_HEADER; 32];
            let mut req = httparse::Request::new(&mut headers);
            match req.parse(&bytes).ok()? {
                httparse::Status::Partial => continue,
                httparse::Status::Complete(end) => {
                    if req.method != Some("POST") {
                        return None;
                    }
                    let mut len = None;
                    let mut auth = None;
                    let mut caller = None;
                    for h in req.headers.iter() {
                        if h.name.eq_ignore_ascii_case("transfer-encoding") {
                            return None;
                        }
                        if h.name.eq_ignore_ascii_case("content-length") {
                            if len.is_some() {
                                return None;
                            }
                            len = Some(std::str::from_utf8(h.value).ok()?.parse::<usize>().ok()?);
                        }
                        if h.name.eq_ignore_ascii_case("x-anechoic-component") {
                            if caller.is_some() {
                                return None;
                            }
                            caller = Some(std::str::from_utf8(h.value).ok()?.to_owned());
                        }
                        if h.name.eq_ignore_ascii_case("authorization") {
                            if auth.is_some() {
                                return None;
                            }
                            auth = Some(std::str::from_utf8(h.value).ok()?.to_owned());
                        }
                    }
                    break (end, req.path?.to_owned(), caller, auth, len?);
                }
            }
        };
        if length > 16 * 1024 * 1024 {
            return None;
        }
        while bytes.len() < end + length {
            let n = stream.read(&mut buf).ok()?;
            if n == 0 {
                return None;
            }
            bytes.extend_from_slice(&buf[..n]);
        }
        let reply = route(
            &state,
            &path,
            caller.as_deref(),
            auth.as_deref(),
            &bytes[end..end + length],
        );
        if state.query_only && path == "/database" {
            query_event = Some(diagnostic::query_response(&state.instance, &reply));
        }
        Some(reply)
    })()
    .unwrap_or((
        400,
        json!({"error":{"code":"value_error","message":"Invalid request"}}),
    ));
    let body = serde_json::to_vec(&response.1).unwrap_or_default();
    let body = if body.len() > 8 * 1024 * 1024 {
        if query_event.is_some() {
            query_event = Some(diagnostic::query_response(
                &state.instance,
                &(200, json!({"error":{"code":"query_error"}})),
            ));
        }
        b"{\"error\":{\"code\":\"query_error\",\"message\":\"Read result exceeds limit\"}}".to_vec()
    } else {
        body
    };
    let reason = match response.0 {
        200 => "OK",
        403 => "Forbidden",
        404 => "Not Found",
        409 => "Conflict",
        503 => "Service Unavailable",
        _ => "Bad Request",
    };
    let failure = write_response(&mut stream, response.0, reason, &body);
    state.active.fetch_sub(1, Ordering::Release);
    if let Some(mut event) = query_event {
        if failure.is_some() {
            event["outcome"] = json!("unknown");
        }
        diagnostic::emit(&event);
    }
    if let Some((phase, error)) = failure {
        diagnostic::emit(&diagnostic::response_failure(phase, response.0, &error));
    }
}

fn write_response(
    stream: &mut impl Write,
    status: u16,
    reason: &str,
    body: &[u8],
) -> Option<(&'static str, std::io::Error)> {
    let header = write!(
        stream,
        "HTTP/1.1 {} {}\r\nContent-Type: application/json\r\nContent-Length: {}\r\nConnection: close\r\n\r\n",
        status,
        reason,
        body.len()
    );
    let written_body = stream.write_all(body);
    header
        .err()
        .map(|e| ("response_header", e))
        .or_else(|| written_body.err().map(|e| ("response_body", e)))
}

fn run(phase: &mut &'static str) -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    let args: Vec<String> = env::args().collect();
    if args.get(1).is_some_and(|arg| arg == "--databases") {
        return multi_database::run(&args, phase);
    }
    if !query_entry(&args) {
        return Err("Expected an owner-supplied read-only query database".into());
    }
    run_args(args, phase, None, None, None)
}

fn query_entry(args: &[String]) -> bool {
    args.len() == 7
        && !args[1].starts_with('-')
        && args.get(6).is_some_and(|arg| arg == "--query-generation")
}

fn run_args(
    mut args: Vec<String>,
    phase: &mut &'static str,
    ready: Option<std::sync::mpsc::Sender<()>>,
    database_identity: Option<(u64, u64)>,
    start: Option<std::sync::mpsc::Receiver<()>>,
) -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    let fixture = args.get(1).is_some_and(|arg| arg == "--fixture-grant");
    if fixture {
        args.remove(1);
    }
    let profile = match args.get(1).map(String::as_str) {
        Some("--fixture-publication") => typed_publication::Profile::ReducedFixture,
        Some("--fixture-declared-content") => typed_publication::Profile::DeclaredContentFixture,
        _ => typed_publication::Profile::Native,
    };
    if profile != typed_publication::Profile::Native {
        if fixture || !cfg!(feature = "fixture-publication") {
            return Err("Publication fixture profiles require a fixture build".into());
        }
        args.remove(1);
    }
    let await_startup = args.get(6).is_some_and(|arg| arg == "--await-startup");
    let query_only = args.get(6).is_some_and(|arg| arg == "--query-generation");
    if query_only && (fixture || profile != typed_publication::Profile::Native) {
        return Err("Query generation requires scoped grants".into());
    }
    if args.len() != 6 + usize::from(await_startup || query_only) {
        return Err("usage: anechoic-db-kernel-beta [--fixture-grant] DATABASE SOCKET INSTANCE_ID GRANT_FILE EXTENSION_DIRECTORY [--await-startup]".into());
    }
    let meta = fs::symlink_metadata(&args[4])?;
    if !meta.file_type().is_file()
        || meta.mode() & 0o077 != 0
        || meta.uid() != unsafe { getuid() }
        || meta.len() > 16384
    {
        return Err("grant file must be a private regular file".into());
    }
    let grant = fs::read_to_string(&args[4])?;
    let grant = grant.trim_end_matches('\n').to_string();
    if grant.is_empty() || args[3].is_empty() {
        return Err("empty Project binding or grant".into());
    }
    let socket = Path::new(&args[2]);
    let admission = if query_only {
        admission::Admission::query_only(&grant, &args[3], socket)?
    } else if fixture {
        admission::Admission::Fixture(grant)
    } else {
        admission::Admission::scoped(&grant, &args[3], socket, await_startup, profile)?
    };
    let parent = socket
        .parent()
        .ok_or("socket requires a private parent directory")?;
    let parent_meta = fs::symlink_metadata(parent)?;
    if !socket.is_absolute()
        || !parent_meta.is_dir()
        || parent_meta.mode() & 0o077 != 0
        || parent_meta.uid() != unsafe { getuid() }
        || parent.canonicalize()? != parent
        || fs::symlink_metadata(socket).is_ok()
    {
        return Err("socket directory or path is unavailable or unsafe".into());
    }
    let db_path = Path::new(&args[1]);
    if !db_path.is_absolute()
        || (database_identity.is_none() && db_path.parent() != Some(parent))
        || db_path == socket
    {
        return Err("checkpoint database must be inside the private socket directory".into());
    }
    match fs::symlink_metadata(db_path) {
        Ok(info) if !info.file_type().is_file() || info.uid() != unsafe { getuid() } => {
            return Err("database path must be a regular owned file".into());
        }
        Err(e) if e.kind() != std::io::ErrorKind::NotFound => return Err(e.into()),
        _ => {}
    }
    if let Some(expected) = database_identity {
        let info = fs::symlink_metadata(db_path)?;
        if !query_only || !info.file_type().is_file() || (info.dev(), info.ino()) != expected {
            return Err("Database identity changed before open".into());
        }
    }
    *phase = "database_open";
    let generation = if query_only {
        Some(Database::open_read_only(&args[1], &args[5])?)
    } else {
        None
    };
    if let Some(expected) = database_identity {
        let info = fs::symlink_metadata(db_path)?;
        if !info.file_type().is_file() || (info.dev(), info.ino()) != expected {
            return Err("Database identity changed during open".into());
        }
    }
    let db = if query_only {
        Database::open(":memory:", &args[5])?
    } else {
        Database::open(&args[1], &args[5])?
    };
    *phase = "database_connect";
    let writer = db.connect()?;
    let r1 = generation.as_ref().unwrap_or(&db).connect()?;
    let r2 = generation.as_ref().unwrap_or(&db).connect()?;
    *phase = "extension_load";
    for conn in [&writer, &r1, &r2] {
        conn.exec("LOAD duckpgq")?;
        conn.exec("SET active_grammar_extensions = ['duckpgq']")?;
    }
    *phase = "database_initialize";
    writer.exec("SET enable_external_access = false")?;
    writer.exec("SET autoinstall_known_extensions = false")?;
    writer.exec("SET autoload_known_extensions = false")?;
    writer.exec("SET lock_configuration = true")?;
    if query_only {
        r1.exec("SET enable_external_access = false")?;
        r1.exec("SET autoinstall_known_extensions = false")?;
        r1.exec("SET autoload_known_extensions = false")?;
        r1.exec("SET lock_configuration = true")?;
    }
    writer.exec("CREATE SCHEMA IF NOT EXISTS workbench_results")?;
    writer.exec("CREATE TABLE IF NOT EXISTS query_log_records (log_id VARCHAR PRIMARY KEY, \"at\" TIMESTAMPTZ, sql VARCHAR, outcome VARCHAR, error VARCHAR, row_count BIGINT, column_count BIGINT)")?;
    writer.exec(
        "CREATE VIEW IF NOT EXISTS query_log AS SELECT * FROM query_log_records
        WHERE \"at\" > current_timestamp - INTERVAL 48 HOURS",
    )?;
    writer.exec(
        "CREATE SCHEMA IF NOT EXISTS ops;
        CREATE VIEW IF NOT EXISTS ops.query_log_records AS SELECT * FROM main.query_log_records;
        CREATE VIEW IF NOT EXISTS ops.query_log AS SELECT * FROM main.query_log",
    )?;
    writer.exec("CREATE SCHEMA IF NOT EXISTS c115_private")?;
    if !query_only {
        saved::init(&writer)?;
        workspace::init(&writer)?;
    }
    results::init(&writer)?;
    let (log_tx, log_rx) = std::sync::mpsc::sync_channel(128);
    let result_ttl = match env::var("C115_RESULT_TTL_SECONDS") {
        Ok(value) => Duration::from_secs(value.parse()?),
        Err(env::VarError::NotPresent) => Duration::from_secs(3600),
        Err(error) => return Err(error.into()),
    };
    let expanded_all = admission
        .publication()
        .and_then(|binding| typed_publication::ExpandedLimits::selected_profile(binding.profile));
    let state = Arc::new(State {
        writer: Mutex::new(writer),
        query_only,
        readers: vec![Mutex::new(r1), Mutex::new(r2)],
        next: AtomicUsize::new(0),
        await_startup: std::sync::atomic::AtomicBool::new(await_startup),
        active: AtomicUsize::new(0),
        instance: args[3].clone(),
        fixture_directory: Some(parent.to_owned()),
        result_ttl,
        admission,
        uploads: Mutex::default(),
        expanded_all,
        _database: db,
        _generation_database: generation,
        publication: std::sync::RwLock::new(()),
        unsaved_run: std::sync::RwLock::new(()),
        run_log: std::sync::RwLock::new(()),
        results: Mutex::new(std::collections::HashMap::new()),
        workspaces: Mutex::new(workspace::WorkspaceResults::default()),
        log_tx,
        #[cfg(test)]
        pause: Mutex::new(None),
        #[cfg(test)]
        read_barrier: Mutex::new(None),
        #[cfg(test)]
        writer_lock_probe: Mutex::new(None),
    });
    start_logging(&state, log_rx);
    typed_publication::start_expiry(&state);
    *phase = "socket_bind";
    let listener = UnixListener::bind(socket)?;
    let _owned_socket = if database_identity.is_some() {
        Some(multi_database::SocketGuard::new(socket)?)
    } else {
        None
    };
    fs::set_permissions(socket, fs::Permissions::from_mode(0o600))?;
    if let Some(ready) = ready {
        ready.send(())?;
    }
    if let Some(start) = start {
        start.recv()?;
    }
    *phase = "serve";
    for stream in listener.incoming() {
        let stream = stream?;
        if state.active.fetch_add(1, Ordering::AcqRel) >= 32 {
            state.active.fetch_sub(1, Ordering::Release);
            continue;
        }
        let state = Arc::clone(&state);
        thread::spawn(move || serve(stream, state));
    }
    Ok(())
}
fn main() {
    let mut phase = "admission";
    if let Err(e) = run(&mut phase) {
        diagnostic::emit(&diagnostic::startup(phase, e.as_ref()));
        std::process::exit(1);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::sync::mpsc;

    #[test]
    fn shipping_entry_requires_explicit_query_generation() {
        let args = |items: &[&str]| {
            items
                .iter()
                .map(|item| (*item).to_owned())
                .collect::<Vec<_>>()
        };
        assert!(query_entry(&args(&[
            "server",
            "/db",
            "/socket",
            "instance",
            "/grant",
            "/extensions",
            "--query-generation"
        ])));
        assert!(!query_entry(&args(&[
            "server",
            "/db",
            "/socket",
            "instance",
            "/grant",
            "/extensions"
        ])));
        assert!(!query_entry(&args(&[
            "server",
            "/db",
            "/socket",
            "instance",
            "/grant",
            "/extensions",
            "--await-startup"
        ])));
        assert!(!query_entry(&args(&[
            "server",
            "--fixture-grant",
            "/db",
            "/socket",
            "instance",
            "/grant",
            "--query-generation"
        ])));
    }

    #[test]
    fn diagnostic_response_write_failure_is_bounded_and_does_not_skip_body() {
        struct Sink {
            fail_body: bool,
            writes: usize,
            saw_body: bool,
        }
        impl std::io::Write for Sink {
            fn write(&mut self, data: &[u8]) -> std::io::Result<usize> {
                self.writes += 1;
                if data == b"BODY" {
                    self.saw_body = true;
                }
                if (!self.fail_body && self.writes == 1) || (self.fail_body && data == b"BODY") {
                    return Err(std::io::Error::new(
                        std::io::ErrorKind::BrokenPipe,
                        "/secret",
                    ));
                }
                Ok(data.len())
            }
            fn flush(&mut self) -> std::io::Result<()> {
                Ok(())
            }
        }
        for (fail_body, phase) in [(false, "response_header"), (true, "response_body")] {
            let mut sink = Sink {
                fail_body,
                writes: 0,
                saw_body: false,
            };
            let (actual, error) = super::write_response(&mut sink, 200, "OK", b"BODY").unwrap();
            assert_eq!(actual, phase);
            assert!(sink.saw_body);
            let event = super::diagnostic::response_failure(actual, 200, &error).to_string();
            assert!(event.contains("io_broken_pipe"));
            assert!(!event.contains("/secret"));
            assert!(!event.contains("BODY"));
        }
    }

    #[path = "publication_tests.rs"]
    mod publication_tests;

    struct PendingSignal<'a, T>(&'a Mutex<Option<T>>);

    impl<T> Drop for PendingSignal<'_, T> {
        fn drop(&mut self) {
            drop(
                self.0
                    .lock()
                    .unwrap_or_else(|poisoned| poisoned.into_inner())
                    .take(),
            );
        }
    }

    #[test]
    fn query_generation_serves_check_run_page_without_project_writes() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("generation.duckdb");
        {
            let db = Database::open(path.to_str().unwrap(), "").unwrap();
            let conn = db.connect().unwrap();
            conn.exec("CREATE TABLE atoms (reference VARCHAR, relative_path VARCHAR, filename VARCHAR, status_group VARCHAR)").unwrap();
            conn.exec("INSERT INTO atoms VALUES ('AN-S-001', '.', 'AN-S-001.md', 'Current')")
                .unwrap();
            conn.exec("CREATE TABLE native_references (reference VARCHAR, exact_ref VARCHAR)")
                .unwrap();
            conn.exec("INSERT INTO native_references VALUES ('AN-S-001','AN-S-001@1')")
                .unwrap();
            conn.exec("CREATE TABLE int_lifecycle_generation (id VARCHAR, model VARCHAR, structure VARCHAR)").unwrap();
            conn.exec(&format!(
                "INSERT INTO int_lifecycle_generation VALUES ('{}','model','structure')",
                "a".repeat(64)
            ))
            .unwrap();
            conn.exec("CREATE TABLE mrt_project_structure (component_id VARCHAR, parent VARCHAR, source_path VARCHAR, fields VARCHAR, component_extra VARCHAR, ref VARCHAR, sha256 VARCHAR)").unwrap();
        }
        let generation = Database::open_read_only(path.to_str().unwrap(), "").unwrap();
        let scratch = Database::open(":memory:", "").unwrap();
        let writer = scratch.connect().unwrap();
        writer.exec("CREATE SCHEMA workbench_results").unwrap();
        writer.exec("CREATE SCHEMA c115_private").unwrap();
        results::init(&writer).unwrap();
        let token = "x".repeat(32);
        let lifecycle_token = "y".repeat(32);
        let grant = json!({"instance_id":"test", "grants":[
            {"component":"C45", "token":token, "operations":["check","run","page","pin","unpin","drop"]},
            {"component":"C111", "token":lifecycle_token, "operations":["select"]}
        ]})
        .to_string();
        let admission =
            admission::Admission::query_only(&grant, "test", &dir.path().join("socket")).unwrap();
        let (log_tx, log_rx) = std::sync::mpsc::sync_channel(128);
        let state = State {
            writer: Mutex::new(writer),
            query_only: true,
            readers: vec![Mutex::new(generation.connect().unwrap())],
            next: AtomicUsize::new(0),
            await_startup: std::sync::atomic::AtomicBool::new(false),
            active: AtomicUsize::new(0),
            instance: "test".into(),
            fixture_directory: None,
            result_ttl: Duration::from_secs(3600),
            uploads: Mutex::default(),
            expanded_all: None,
            admission,
            _database: scratch,
            _generation_database: Some(generation),
            publication: std::sync::RwLock::new(()),
            unsaved_run: std::sync::RwLock::new(()),
            run_log: std::sync::RwLock::new(()),
            results: Mutex::new(std::collections::HashMap::new()),
            workspaces: Mutex::new(workspace::WorkspaceResults::default()),
            log_tx,
            pause: Mutex::new(None),
            read_barrier: Mutex::new(None),
            writer_lock_probe: Mutex::new(None),
        };
        let authorization = format!("Bearer {token}");
        let call = |operation: &str, args: Value| {
            let kwargs = if matches!(operation, "run" | "page") {
                json!({"result_delivery":"inline"})
            } else {
                json!({})
            };
            let body =
                json!({"instance_id":"test", "operation":operation, "args":args, "kwargs":kwargs})
                    .to_string();
            route(
                &state,
                "/database",
                Some("C45"),
                Some(&authorization),
                body.as_bytes(),
            )
        };
        let lifecycle_auth = format!("Bearer {lifecycle_token}");
        let catalog_body = json!({"instance_id":"test"}).to_string();
        let catalog = route(
            &state,
            "/database/lifecycle-catalog",
            Some("C111"),
            Some(&lifecycle_auth),
            catalog_body.as_bytes(),
        );
        assert_eq!(catalog.0, 200, "{catalog:?}");
        assert_eq!(catalog.1["result"]["rows"].as_array().unwrap().len(), 1);
        assert_eq!(
            route(
                &state,
                "/database/lifecycle-catalog",
                Some("C45"),
                Some(&authorization),
                catalog_body.as_bytes()
            )
            .0,
            403
        );
        assert_eq!(
            route(
                &state,
                "/database/read",
                Some("C111"),
                Some(&lifecycle_auth),
                catalog_body.as_bytes()
            )
            .0,
            403
        );
        for path in [
            "/database/write",
            "/database/startup-publication",
            "/database/atom-publication",
            "/database/rebuild-publication",
            "/database/graph-publication",
        ] {
            assert_eq!(
                route(&state, path, Some("C45"), Some(&authorization), b"{}").0,
                403,
                "{path} must not be exposed"
            );
        }
        let check = call("check", json!(["SELECT reference FROM atoms"]));
        assert_eq!(check.1["result"]["valid"], true, "{check:?}");
        let run = call("run", json!(["SELECT reference FROM atoms"]));
        assert_eq!(run.0, 200);
        assert_eq!(run.1["result"]["rows"], json!([["AN-S-001"]]), "{run:?}");
        let id = run.1["result"]["query_id"].as_str().unwrap();
        assert_eq!(
            call("page", json!([id, 0])).1["result"]["rows"],
            json!([["AN-S-001"]])
        );
        assert_eq!(call("pin", json!([id])).1["result"]["changed"], true);
        assert_eq!(call("unpin", json!([id])).1["result"]["changed"], true);
        assert_eq!(call("drop", json!([id])).1["result"]["changed"], true);
        assert_eq!(
            call("page", json!([id, 0])).1["error"]["message"],
            "unknown query_id"
        );
        assert_eq!(
            call("run", json!(["INSERT INTO atoms VALUES ('BAD')"])).1["error"]["code"],
            "query_error"
        );
        let before = state.results.lock().unwrap().len();
        let save = json!({
            "instance_id":"test", "operation":"run",
            "args":["SELECT error('must not execute')"],
            "kwargs":{"save":true,"result_delivery":"inline"}
        });
        let refused = results::operation(&state, &serde_json::to_vec(&save).unwrap());
        assert_eq!(refused["error"]["code"], "value_error");
        assert_eq!(state.results.lock().unwrap().len(), before);
        assert_eq!(
            route(
                &state,
                "/database",
                Some("C45"),
                Some(&authorization),
                &serde_json::to_vec(&save).unwrap()
            )
            .0,
            403
        );
        assert_eq!(
            route(
                &state,
                "/database/write",
                Some("C45"),
                Some(&authorization),
                b"{}"
            )
            .0,
            403
        );
        drop(log_rx);
    }

    fn fixture(instance: &str) -> Arc<State> {
        fixture_at(instance, ":memory:")
    }
    fn fixture_at(instance: &str, database: &str) -> Arc<State> {
        fixture_base(instance, database, true)
    }
    fn fixture_base(instance: &str, database: &str, seed: bool) -> Arc<State> {
        fixture_with_limits(instance, database, seed, None)
    }
    fn fixture_with_limits(
        instance: &str,
        database: &str,
        seed: bool,
        expanded_all: Option<typed_publication::ExpandedLimits>,
    ) -> Arc<State> {
        let dir = env::var("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY")
            .expect("DuckPGQ extension directory required");
        let db = Database::open(database, &dir).unwrap();
        let writer = db.connect().unwrap();
        let a = db.connect().unwrap();
        let b = db.connect().unwrap();
        for conn in [&writer, &a, &b] {
            conn.exec("LOAD duckpgq").unwrap();
            conn.exec("SET active_grammar_extensions = ['duckpgq']")
                .unwrap();
        }
        if seed {
            writer.exec("CREATE TABLE data(i INTEGER)").unwrap();
            writer.exec("INSERT INTO data VALUES (1)").unwrap();
        }
        for sql in [
            "SET enable_external_access = false",
            "SET autoinstall_known_extensions = false",
            "SET autoload_known_extensions = false",
            "SET lock_configuration = true",
        ] {
            writer.exec(sql).unwrap();
        }
        writer
            .exec("CREATE SCHEMA IF NOT EXISTS workbench_results")
            .unwrap();
        writer.exec("CREATE TABLE IF NOT EXISTS query_log_records (log_id VARCHAR PRIMARY KEY, \"at\" TIMESTAMPTZ, sql VARCHAR, outcome VARCHAR, error VARCHAR, row_count BIGINT, column_count BIGINT)").unwrap();
        saved::init(&writer).unwrap();
        results::init(&writer).unwrap();
        workspace::init(&writer).unwrap();
        let (log_tx, log_rx) = std::sync::mpsc::sync_channel(128);
        let state = Arc::new(State {
            writer: Mutex::new(writer),
            query_only: false,
            readers: vec![Mutex::new(a), Mutex::new(b)],
            next: AtomicUsize::new(0),
            await_startup: std::sync::atomic::AtomicBool::new(false),
            active: AtomicUsize::new(0),
            instance: instance.into(),
            fixture_directory: None,
            result_ttl: Duration::from_secs(3600),
            uploads: Mutex::default(),
            expanded_all,
            admission: admission::Admission::Fixture("secret".into()),
            _database: db,
            _generation_database: None,
            publication: std::sync::RwLock::new(()),
            unsaved_run: std::sync::RwLock::new(()),
            run_log: std::sync::RwLock::new(()),
            results: Mutex::new(std::collections::HashMap::new()),
            workspaces: Mutex::new(workspace::WorkspaceResults::default()),
            log_tx,
            pause: Mutex::new(None),
            read_barrier: Mutex::new(None),
            writer_lock_probe: Mutex::new(None),
        });
        start_logging(&state, log_rx);
        state
    }
    struct SocketFixture {
        path: String,
        stop: Arc<std::sync::atomic::AtomicBool>,
        listener: Option<thread::JoinHandle<()>>,
    }
    impl std::ops::Deref for SocketFixture {
        type Target = str;
        fn deref(&self) -> &str {
            &self.path
        }
    }
    impl Drop for SocketFixture {
        fn drop(&mut self) {
            self.stop.store(true, Ordering::Release);
            self.listener.take().unwrap().join().unwrap();
            let path = Path::new(&self.path);
            fs::remove_file(path).unwrap();
            fs::remove_dir(path.parent().unwrap()).unwrap();
        }
    }
    fn start(state: Arc<State>) -> SocketFixture {
        let id = uuid::Uuid::new_v4().simple().to_string();
        let dir = std::env::temp_dir().join(format!("c115-{}", &id[..12]));
        fs::create_dir(&dir).unwrap();
        let path = dir.join("s");
        let listener = UnixListener::bind(&path).unwrap();
        listener.set_nonblocking(true).unwrap();
        let stop = Arc::new(std::sync::atomic::AtomicBool::new(false));
        let stopping = Arc::clone(&stop);
        let listener = thread::spawn(move || {
            while !stopping.load(Ordering::Acquire) {
                match listener.accept() {
                    Ok((stream, _)) => {
                        stream.set_nonblocking(false).unwrap();
                        let state = Arc::clone(&state);
                        state.active.fetch_add(1, Ordering::Relaxed);
                        thread::spawn(move || serve(stream, state));
                    }
                    Err(e) if e.kind() == std::io::ErrorKind::WouldBlock => {
                        thread::sleep(Duration::from_millis(5))
                    }
                    Err(e) => panic!("test listener failed: {e}"),
                }
            }
        });
        SocketFixture {
            path: path.to_str().unwrap().into(),
            stop,
            listener: Some(listener),
        }
    }
    fn call(socket: &str, path: &str, payload: Value, grant: Option<&str>) -> (u16, Value) {
        let mut stream = UnixStream::connect(socket).unwrap();
        let data = serde_json::to_vec(&payload).unwrap();
        let auth = grant
            .map(|v| format!("Authorization: Bearer {v}\r\n"))
            .unwrap_or_default();
        write!(
            stream,
            "POST {path} HTTP/1.1\r\nHost: private\r\n{auth}Content-Length: {}\r\n\r\n",
            data.len()
        )
        .unwrap();
        stream.write_all(&data).unwrap();
        let mut response = String::new();
        stream.read_to_string(&mut response).unwrap();
        let (head, body) = response.split_once("\r\n\r\n").unwrap();
        (
            head.split_whitespace().nth(1).unwrap().parse().unwrap(),
            serde_json::from_str(body).unwrap(),
        )
    }
    fn read(socket: &str, instance: &str, sql: &str) -> (u16, Value) {
        call(
            socket,
            "/database/read",
            json!({"instance_id":instance,"sql":sql}),
            None,
        )
    }
    fn write(socket: &str, instance: &str, statements: Value, grant: Option<&str>) -> (u16, Value) {
        call(
            socket,
            "/database/write",
            json!({"instance_id":instance,"statements":statements}),
            grant,
        )
    }
    #[test]
    fn reader_transaction_keeps_snapshot_across_commit() {
        let state = fixture("snapshot");
        let reader = state.readers[0].lock().unwrap();
        reader.exec("BEGIN TRANSACTION READ ONLY").unwrap();
        reader
            .exec("SELECT CASE WHEN count(*) = 1 THEN 1 ELSE error('wrong snapshot') END FROM data")
            .unwrap();
        let writer = state.writer.lock().unwrap();
        writer.exec("INSERT INTO data VALUES (2)").unwrap();
        reader
            .exec(
                "SELECT CASE WHEN count(*) = 1 THEN 1 ELSE error('snapshot changed') END FROM data",
            )
            .unwrap();
        reader.exec("ROLLBACK").unwrap();
        reader
            .exec("SELECT CASE WHEN count(*) = 2 THEN 1 ELSE error('commit missing') END FROM data")
            .unwrap();
    }
    #[test]
    fn read_snapshot_can_be_materialized_while_writer_is_pending() {
        let state = fixture("materialization");
        let writer = state.writer.lock().unwrap();
        writer.exec("BEGIN TRANSACTION").unwrap();
        writer.exec("INSERT INTO data VALUES (2)").unwrap();
        let reader = state.readers[0].lock().unwrap();
        reader.exec("BEGIN TRANSACTION READ ONLY").unwrap();
        reader
            .exec("CREATE TEMP TABLE snapshot_probe AS SELECT i FROM data")
            .unwrap();
        reader.exec("COMMIT").unwrap();
        reader
            .exec("CREATE TABLE workbench_results.snapshot_probe AS SELECT * FROM snapshot_probe")
            .unwrap();
        writer.exec("COMMIT").unwrap();
        reader.exec("SELECT CASE WHEN (SELECT count(*) FROM workbench_results.snapshot_probe) = 1 AND (SELECT count(*) FROM data) = 2 THEN 1 ELSE error('incomplete snapshot') END").unwrap();
    }
    #[test]
    fn two_readers_materialize_results_during_publication() {
        let root = std::env::temp_dir().join(format!("ane-db-beta-disk-{}", std::process::id()));
        fs::create_dir(&root).unwrap();
        let path = root.join("project.duckdb");
        let state = fixture_at("two-results", path.to_str().unwrap());
        let writer = state.writer.lock().unwrap();
        writer.exec("BEGIN TRANSACTION").unwrap();
        writer.exec("DROP TABLE data").unwrap();
        writer.exec("CREATE TABLE data(i INTEGER)").unwrap();
        writer.exec("INSERT INTO data VALUES (2)").unwrap();
        let barrier = Arc::new(std::sync::Barrier::new(3));
        let mut threads = Vec::new();
        for index in 0..2 {
            let state = Arc::clone(&state);
            let barrier = Arc::clone(&barrier);
            threads.push(thread::spawn(move || {
                let reader = state.readers[index].lock().unwrap();
                reader.exec("BEGIN TRANSACTION READ ONLY").unwrap();
                reader
                    .exec("CREATE TEMP TABLE frozen AS SELECT i FROM data")
                    .unwrap();
                reader.exec("COMMIT").unwrap();
                barrier.wait();
                reader
                    .exec(&format!(
                        "CREATE TABLE workbench_results.result_{index} AS SELECT * FROM frozen"
                    ))
                    .unwrap();
            }));
        }
        barrier.wait();
        for handle in threads {
            handle.join().unwrap();
        }
        writer.exec("COMMIT").unwrap();
        for index in 0..2 {
            writer.exec(&format!("SELECT CASE WHEN (SELECT count(*) FROM workbench_results.result_{index} WHERE i = 1) = 1 AND (SELECT count(*) FROM data WHERE i = 2) = 1 THEN 1 ELSE error('wrong result') END")).unwrap();
        }
        drop(writer);
        drop(state);
        fs::remove_dir_all(root).unwrap();
    }
    #[test]
    #[ignore = "requires the externally hash-verified frozen fixture"]
    fn frozen_project_independent_readers_during_commit_and_rollback() {
        let source = env::var("C115_FROZEN_DB").expect("frozen database required");
        let root = env::temp_dir().join(format!("ane-db-frozen-{}", std::process::id()));
        fs::create_dir(&root).unwrap();
        let path = root.join("project.duckdb");
        fs::copy(&source, &path).unwrap();
        let state = fixture_base("frozen-overlap", path.to_str().unwrap(), false);
        let socket = start(Arc::clone(&state));
        let (entered_tx, entered_rx) = mpsc::channel();
        let (release_tx, release_rx) = mpsc::channel();
        *state.pause.lock().unwrap() = Some((entered_tx, release_rx));
        *state.read_barrier.lock().unwrap() = Some(Arc::new(std::sync::Barrier::new(2)));
        let writer_socket = socket.path.clone();
        let pending = Arc::clone(&state);
        let writer = thread::spawn(move || {
            let _pending = PendingSignal(&pending.pause);
            write(
                &writer_socket,
                "frozen-overlap",
                json!([{"sql":"UPDATE atoms SET \"content.summary\" = ? WHERE reference = ?",
                "parameters":["Candidate", "AN-S-2"]}]),
                Some("secret"),
            )
        });
        entered_rx
            .recv()
            .expect("writer reached the staged transaction");
        let sql = "SELECT reference, \"content.summary\" FROM atoms ORDER BY reference";
        let mut readers = Vec::new();
        for _ in 0..2 {
            let socket = socket.path.clone();
            readers.push(thread::spawn(move || read(&socket, "frozen-overlap", sql)));
        }
        for reader in readers {
            assert_eq!(
                reader.join().unwrap(),
                (
                    200,
                    json!({"result":{"rows":[["AN-S-1","Example"],["AN-S-2","Link"]]}})
                )
            );
        }
        *state.read_barrier.lock().unwrap() = None;
        let mut runs = Vec::new();
        for _ in 0..2 {
            let socket = socket.path.clone();
            runs.push(thread::spawn(move || {
                call(
                    &socket,
                    "/database",
                    json!({
                        "instance_id":"frozen-overlap", "operation":"run", "args":[sql],
                        "kwargs":{"page_size":1, "result_delivery":"inline"}
                    }),
                    None,
                )
            }));
        }
        let mut ids = Vec::new();
        for run in runs {
            let (status, body) = run.join().unwrap();
            assert_eq!(status, 200);
            assert_eq!(body["result"]["rows"], json!([["AN-S-1", "Example"]]));
            assert_eq!(body["result"]["row_count"], 2);
            ids.push(body["result"]["query_id"].as_str().unwrap().to_owned());
        }
        assert_ne!(ids[0], ids[1]);
        for id in &ids {
            let page = call(
                &socket,
                "/database",
                json!({
                    "instance_id":"frozen-overlap", "operation":"page", "args":[id,1],
                    "kwargs":{"page_size":1,"result_delivery":"inline"}
                }),
                None,
            );
            assert_eq!(page.1["result"]["rows"], json!([["AN-S-2", "Link"]]));
        }
        release_tx.send(()).unwrap();
        assert_eq!(writer.join().unwrap().0, 200);
        assert_eq!(
            read(&socket, "frozen-overlap", sql).1["result"]["rows"],
            json!([["AN-S-1", "Example"], ["AN-S-2", "Candidate"]])
        );
        let failed = write(
            &socket,
            "frozen-overlap",
            json!([
            {"sql":"UPDATE atoms SET \"content.summary\" = ? WHERE reference = ?",
             "parameters":["Must roll back", "AN-S-2"]},
            {"sql":"INSERT INTO absent_probe VALUES (1)","parameters":[]}]),
            Some("secret"),
        );
        assert_eq!(failed.0, 400);
        assert_eq!(
            read(&socket, "frozen-overlap", sql).1["result"]["rows"],
            json!([["AN-S-1", "Example"], ["AN-S-2", "Candidate"]])
        );
        drop(socket);
        drop(state);
        fs::remove_dir_all(root).unwrap();
    }
    #[test]
    fn workbench_envelope_retains_and_pages_during_writer() {
        let state = fixture("workbench");
        state
            .writer
            .lock()
            .unwrap()
            .exec("INSERT INTO data VALUES (2)")
            .unwrap();
        let socket = start(Arc::clone(&state));
        let (entered_tx, entered_rx) = mpsc::channel();
        let (release_tx, release_rx) = mpsc::channel();
        *state.pause.lock().unwrap() = Some((entered_tx, release_rx));
        let writer_socket = socket.path.clone();
        let pending = Arc::clone(&state);
        let writer = thread::spawn(move || {
            let _pending = PendingSignal(&pending.pause);
            write(
                &writer_socket,
                "workbench",
                json!([{"sql":"INSERT INTO data VALUES (3)","parameters":[]}]),
                Some("secret"),
            )
        });
        entered_rx
            .recv()
            .expect("writer reached the staged transaction");
        let mut runs = Vec::new();
        for _ in 0..2 {
            let socket = socket.path.clone();
            runs.push(thread::spawn(move || call(&socket, "/database", json!({
                "instance_id":"workbench", "operation":"run", "args":["SELECT i FROM data ORDER BY i"],
                "kwargs":{"page_size":1,"cursor_position":null,"save":false,"preview":null,"name":null,"result_delivery":"inline","result_format":"json_matrix"}
            }), None).1));
        }
        let mut ids = Vec::new();
        for handle in runs {
            let response = handle.join().unwrap();
            let result = response
                .get("result")
                .expect("Run must return a retained result");
            assert_eq!(result["rows"], json!([[1]]));
            assert_eq!(
                result["columns"],
                json!([{"name":"i","type":"INTEGER","has_values":true}])
            );
            assert_eq!(result["row_count"], json!(2));
            assert_eq!(result["has_more"], json!(true));
            ids.push(result["query_id"].as_str().unwrap().to_owned());
        }
        assert_ne!(ids[0], ids[1]);
        let page = |id: &str| {
            call(&socket, "/database", json!({
            "instance_id":"workbench", "operation":"page", "args":[id,1],
            "kwargs":{"page_size":1,"grid":null,"preview":null,"result_delivery":"inline","result_format":"json_matrix"}
        }), None).1
        };
        for id in &ids {
            assert_eq!(page(id)["result"]["rows"], json!([[2]]));
        }
        release_tx.send(()).unwrap();
        assert_eq!(writer.join().unwrap().0, 200);
        for id in &ids {
            assert_eq!(page(id)["result"]["rows"], json!([[2]]));
        }
        assert!(
            flush_query_attempts(&state.log_tx),
            "query log writes must succeed"
        );
        let response = read(
            &socket,
            "workbench",
            "SELECT count(*) FROM query_log_records WHERE outcome = 'success'",
        );
        assert_eq!(
            response.1["result"]["rows"],
            json!([[2]]),
            "both retained Runs must enqueue logging"
        );
        let foreign = call(&socket, "/database", json!({"instance_id":"other","operation":"page","args":[ids[0],0],"kwargs":{"result_delivery":"inline"}}), None).1;
        assert!(foreign.get("error").is_some());
    }
    #[test]
    fn untyped_empty_map_matches_current_run_and_page() {
        let socket = start(fixture("untyped-map"));
        let run = call(
            &socket,
            "/database",
            json!({
                "instance_id":"untyped-map", "operation":"run",
                "args":["SELECT MAP() AS empty_map, [NULL] AS one_item, range AS position FROM range(2) ORDER BY range"],
                "kwargs":{"page_size":1,"result_delivery":"inline"}
            }),
            None,
        );
        assert_eq!(run.0, 200, "{}", run.1);
        let result = &run.1["result"];
        assert_eq!(
            result["columns"],
            json!([
                {"name":"empty_map","type":"MAP(\"NULL\", \"NULL\")","has_values":false},
                {"name":"one_item","type":"\"NULL\"[]","has_values":true},
                {"name":"position","type":"BIGINT","has_values":true}
            ])
        );
        assert_eq!(result["rows"], json!([[{}, [null], 0]]));
        assert_eq!(result["row_count"], 2);
        assert_eq!(result["has_more"], true);
        let id = result["query_id"].as_str().unwrap();
        let page = call(
            &socket,
            "/database",
            json!({
                "instance_id":"untyped-map", "operation":"page", "args":[id,1],
                "kwargs":{"page_size":1,"result_delivery":"inline"}
            }),
            None,
        );
        assert_eq!(page.0, 200, "{}", page.1);
        assert_eq!(page.1["result"]["columns"], result["columns"]);
        assert_eq!(page.1["result"]["rows"], json!([[{}, [null], 1]]));
        assert_eq!(page.1["result"]["has_more"], false);

        let typed = call(
            &socket,
            "/database",
            json!({
                "instance_id":"untyped-map", "operation":"run",
                "args":["SELECT MAP()::MAP(VARCHAR, INTEGER) AS empty_map, MAP(['a'], [7]) AS populated"],
                "kwargs":{"result_delivery":"inline"}
            }),
            None,
        );
        assert_eq!(typed.0, 200, "{}", typed.1);
        assert_eq!(typed.1["result"]["rows"], json!([[{}, {"a": 7}]]));
        let unsupported = call(
            &socket,
            "/database",
            json!({
                "instance_id":"untyped-map", "operation":"run",
                "args":["SELECT MAP([1], [2])"],
                "kwargs":{"result_delivery":"inline"}
            }),
            None,
        );
        assert!(unsupported.1.get("error").is_some(), "{}", unsupported.1);
    }
    #[test]
    fn retained_column_visibility_matches_current() {
        let socket = start(fixture("visibility"));
        let run = |sql: &str| {
            let response = call(
                &socket,
                "/database",
                json!({
                    "instance_id":"visibility", "operation":"run", "args":[sql],
                    "kwargs":{"page_size":1,"result_delivery":"inline"}
                }),
                None,
            )
            .1;
            assert!(response.get("result").is_some(), "{response}");
            response["result"].clone()
        };
        let result = run(concat!(
            "SELECT ['.'] AS coverage, []::VARCHAR[] AS deferred, NULL AS nil, ",
            "'' AS blank, 0 AS zero, false AS flag, ' { } '::JSON AS object, ",
            "' [ ] '::JSON AS array, 'null'::JSON AS json_null, ",
            "'\"\"'::JSON AS json_blank, MAP()::MAP(VARCHAR, INTEGER) AS empty_map, ",
            "'[null]'::JSON AS nested, [NULL]::INTEGER[] AS one_item, '[]' AS text"
        ));
        let flags = result["columns"]
            .as_array()
            .unwrap()
            .iter()
            .map(|column| column["has_values"].as_bool().unwrap())
            .collect::<Vec<_>>();
        assert_eq!(
            flags,
            vec![
                true, false, false, false, true, true, false, false, false, false, false, true,
                true, true
            ]
        );
        assert_eq!(result["rows"][0][1], json!([]));
        let empty = run("SELECT NULL AS nil, []::VARCHAR[] AS deferred WHERE false");
        assert!(
            empty["columns"]
                .as_array()
                .unwrap()
                .iter()
                .all(|c| c["has_values"] == true)
        );
        let later = run(
            "SELECT CASE WHEN range = 1 THEN ['later'] ELSE []::VARCHAR[] END AS items FROM range(2)",
        );
        assert_eq!(later["columns"][0]["has_values"], true);
        let id = later["query_id"].as_str().unwrap();
        let page = call(
            &socket,
            "/database",
            json!({
                "instance_id":"visibility", "operation":"page", "args":[id,1],
                "kwargs":{"page_size":1,"result_delivery":"inline"}
            }),
            None,
        )
        .1;
        assert_eq!(page["result"]["rows"], json!([[["later"]]]));
    }
    #[test]
    fn workbench_preview_reports_error_after_cap() {
        let state = fixture("preview-late-error");
        let socket = start(state);
        let (status, response) = call(
            &socket,
            "/database",
            json!({
                "instance_id": "preview-late-error", "operation": "run",
                "args": ["SELECT CASE WHEN i >= 200000 THEN error('late-preview-fault') ELSE i END FROM range(300000) t(i)"],
                "kwargs": {"page_size": 1, "preview": 2500, "result_delivery": "inline"}
            }),
            None,
        );
        assert_eq!(status, 200, "{response}");
        assert_eq!(response["error"]["code"], "query_error");
        assert!(response.get("result").is_none());
    }

    #[test]
    fn workbench_envelope_rejects_writes_and_keeps_preview_metadata() {
        let state = fixture("result-options");
        state
            .writer
            .lock()
            .unwrap()
            .exec("INSERT INTO data VALUES (2)")
            .unwrap();
        let socket = start(state);
        let run = |sql: &str, preview: Value| {
            call(
                &socket,
                "/database",
                json!({
                    "instance_id":"result-options", "operation":"run", "args":[sql],
                    "kwargs":{"page_size":1,"preview":preview,"result_delivery":"inline"}
                }),
                None,
            )
            .1
        };
        let result = run("SELECT i AS x, i AS x FROM data ORDER BY i", json!(1));
        assert_eq!(result["result"]["row_count"], json!(1));
        assert_eq!(result["result"]["rows"], json!([[1, 1]]));
        assert_eq!(
            result["result"]["columns"],
            json!([
                {"name":"x","type":"INTEGER","has_values":true},
                {"name":"x","type":"INTEGER","has_values":true}
            ])
        );
        assert!(
            run(
                "INSERT INTO data VALUES (8); SELECT i FROM data",
                Value::Null
            )
            .get("error")
            .is_some()
        );
        assert!(
            run("SELECT 'NaN'::DOUBLE", Value::Null)
                .get("error")
                .is_some()
        );
        assert_eq!(
            read(&socket, "result-options", "SELECT i FROM data ORDER BY i").1,
            json!({"result":{"rows":[[1],[2]]}})
        );
    }
    #[test]
    fn graph_queries_work_on_both_readers() {
        let state = fixture("graph");
        {
            let writer = state.writer.lock().unwrap();
            writer
                .exec("CREATE TABLE vertices(id INTEGER PRIMARY KEY, ref VARCHAR)")
                .unwrap();
            writer
                .exec("INSERT INTO vertices VALUES (1, 'AN-S-1')")
                .unwrap();
            writer
                .exec("CREATE PROPERTY GRAPH anechoic VERTEX TABLES (vertices LABEL Reference)")
                .unwrap();
        }
        let socket = start(state);
        let workbench = call(&socket, "/database", json!({
            "instance_id":"graph", "operation":"run",
            "args":["SELECT ref FROM GRAPH_TABLE(anechoic MATCH (v:Reference) COLUMNS (v.ref))"],
            "kwargs":{"result_delivery":"inline"}
        }), None).1;
        assert_eq!(workbench["result"]["rows"], json!([["AN-S-1"]]));
        for _ in 0..2 {
            let result = read(
                &socket,
                "graph",
                "SELECT ref FROM GRAPH_TABLE(anechoic MATCH (v:Reference) COLUMNS (v.ref))",
            );
            assert_eq!(result.1, json!({"result":{"rows":[["AN-S-1"]]}}));
        }
    }
    #[test]
    fn socket_handles_partial_request_eof_without_deadlines() {
        let state = fixture("socket-termination");
        state.active.store(1, Ordering::Release);
        let (mut client, server) = UnixStream::pair().unwrap();
        let observed = server.try_clone().unwrap();
        let worker_state = Arc::clone(&state);
        let worker = thread::spawn(move || serve(server, worker_state));

        client
            .write_all(b"POST /database/read HTTP/1.1\r\nContent-Length: 2\r\n\r\n{")
            .unwrap();
        client.shutdown(std::net::Shutdown::Write).unwrap();
        worker.join().unwrap();
        assert_eq!(state.active.load(Ordering::Acquire), 0);
        assert_eq!(observed.read_timeout().unwrap(), None);
        assert_eq!(observed.write_timeout().unwrap(), None);
        drop(observed);

        let mut response = String::new();
        client.read_to_string(&mut response).unwrap();
        assert!(response.starts_with("HTTP/1.1 400 "));
        assert!(response.contains("Invalid request"));
    }

    #[test]
    fn socket_releases_admission_on_peer_disconnect() {
        let state = fixture("socket-disconnect");
        state.active.store(1, Ordering::Release);
        let (client, server) = UnixStream::pair().unwrap();
        drop(client);
        serve(server, Arc::clone(&state));
        assert_eq!(state.active.load(Ordering::Acquire), 0);
    }

    #[test]
    fn query_log_fence_refuses_failed_acknowledgement_or_channel_loss() {
        for reply in [Some(false), None] {
            let (log, events) = mpsc::sync_channel(0);
            let worker = thread::spawn(move || {
                let LogEvent::Fence(acknowledge) = events.recv().unwrap() else {
                    panic!("expected query-log Fence");
                };
                if let Some(outcome) = reply {
                    acknowledge.send(outcome).unwrap();
                }
            });
            assert!(!flush_query_attempts(&log));
            worker.join().unwrap();
        }

        let (log, events) = mpsc::sync_channel(0);
        drop(events);
        assert!(!flush_query_attempts(&log));
    }

    #[test]
    fn socket_readers_writer_isolation_and_rollback() {
        let state = fixture("project-a");
        let socket = start(Arc::clone(&state));
        let other = fixture("project-b");
        let socket_b = start(other);
        let (entered_tx, entered_rx) = mpsc::channel();
        let (release_tx, release_rx) = mpsc::channel();
        *state.pause.lock().unwrap() = Some((entered_tx, release_rx));
        let first_socket = socket.path.clone();
        let pending = Arc::clone(&state);
        let first = thread::spawn(move || {
            let _pending = PendingSignal(&pending.pause);
            write(
                &first_socket,
                "project-a",
                json!([{"sql":"INSERT INTO data VALUES (?)","parameters":[2]}]),
                Some("secret"),
            )
        });
        entered_rx
            .recv()
            .expect("writer reached the staged transaction");
        let barrier = Arc::new(std::sync::Barrier::new(3));
        *state.read_barrier.lock().unwrap() = Some(Arc::clone(&barrier));
        let x = socket.path.clone();
        let y = socket.path.clone();
        let first_read =
            thread::spawn(move || read(&x, "project-a", "SELECT i FROM data ORDER BY i"));
        let second_read =
            thread::spawn(move || read(&y, "project-a", "SELECT i FROM data ORDER BY i"));
        barrier.wait();
        *state.read_barrier.lock().unwrap() = None;
        for r in [first_read.join().unwrap(), second_read.join().unwrap()] {
            assert_eq!(r.1, json!({"result":{"rows":[[1]]}}));
        }
        let (probe_tx, probe_rx) = mpsc::channel();
        *state.writer_lock_probe.lock().unwrap() = Some(probe_tx);
        let second_socket = socket.path.clone();
        let pending = Arc::clone(&state);
        let second = thread::spawn(move || {
            let _pending = PendingSignal(&pending.writer_lock_probe);
            write(
                &second_socket,
                "project-a",
                json!([{"sql":"INSERT INTO data VALUES (?)","parameters":[3]}]),
                Some("secret"),
            )
        });
        assert!(
            probe_rx
                .recv()
                .expect("second writer reached the writer lock"),
            "the first transaction must exclude the second writer"
        );
        assert_eq!(
            read(&socket_b, "project-b", "SELECT i FROM data").1,
            json!({"result":{"rows":[[1]]}})
        );
        release_tx.send(()).unwrap();
        assert_eq!(first.join().unwrap().0, 200);
        assert_eq!(second.join().unwrap().0, 200);
        assert_eq!(
            read(&socket, "project-a", "SELECT i FROM data ORDER BY i").1,
            json!({"result":{"rows":[[1],[2],[3]]}})
        );
        let failed = json!([{"sql":"INSERT INTO data VALUES (4)","parameters":[]},{"sql":"INSERT INTO missing VALUES (5)","parameters":[]}]);
        assert_eq!(write(&socket, "project-a", failed, Some("secret")).0, 400);
        assert_eq!(
            read(&socket, "project-a", "SELECT i FROM data ORDER BY i").1,
            json!({"result":{"rows":[[1],[2],[3]]}})
        );
        assert_eq!(
            write(
                &socket,
                "project-a",
                json!([{"sql":"INSERT INTO data VALUES (7)","parameters":[]}]),
                None
            )
            .0,
            403
        );
        assert_eq!(
            write(
                &socket,
                "project-b",
                json!([{"sql":"INSERT INTO data VALUES (7)","parameters":[]}]),
                Some("secret")
            )
            .0,
            403
        );
        assert!(
            read(&socket, "project-b", "SELECT i FROM data")
                .1
                .get("error")
                .is_some()
        );
        assert!(
            read(
                &socket,
                "project-a",
                "INSERT INTO data VALUES (9); SELECT * FROM data"
            )
            .1
            .get("error")
            .is_some()
        );
        assert_eq!(
            read(
                &socket,
                "project-a",
                "SELECT array_contains(current_setting('active_grammar_extensions'), 'duckpgq')"
            )
            .1,
            json!({"result":{"rows":[[true]]}})
        );
        assert_eq!(
            read(
                &socket,
                "project-a",
                "SELECT current_setting('enable_external_access')"
            )
            .1,
            json!({"result":{"rows":[[false]]}})
        );
        assert!(
            read(
                &socket,
                "project-a",
                "SELECT * FROM read_csv('/etc/passwd')"
            )
            .1
            .get("error")
            .is_some()
        );
        assert_eq!(
            read(&socket, "project-a", "SELECT i FROM data ORDER BY i").1,
            json!({"result":{"rows":[[1],[2],[3]]}})
        );
    }
}
