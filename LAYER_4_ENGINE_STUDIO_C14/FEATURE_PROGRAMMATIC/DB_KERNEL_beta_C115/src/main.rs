mod admission;
mod database;
mod delivery;
mod diagnostic;
mod grid;
mod lifecycle;
mod multi_database;
mod output;
mod results;
mod toon;
mod values;

unsafe extern "C" {
    fn getuid() -> u32;
    fn flock(fd: i32, operation: i32) -> i32;
}
use database::{Connection, Database};
use serde_json::{Value, json};
use std::{
    env, fs,
    io::{Read, Write},
    os::unix::{
        fs::{MetadataExt, OpenOptionsExt, PermissionsExt},
        io::AsRawFd,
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

struct State {
    // Serializes query-local scratch writes and Result cleanup.
    writer: Mutex<Connection>,
    readers: Vec<Mutex<Connection>>,
    next: AtomicUsize,
    active: AtomicUsize,
    instance: String,
    fixture_directory: Option<std::path::PathBuf>,
    result_ttl: Duration,
    admission: admission::Admission,
    _database: Database,
    _generation_database: Option<Database>,
    results: Mutex<std::collections::HashMap<String, results::Retained>>,
    _query_log_guard: Option<fs::File>,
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

fn route(
    state: &State,
    path: &str,
    caller: Option<&str>,
    authorization: Option<&str>,
    body: &[u8],
) -> (u16, Value) {
    if !matches!(
        path,
        "/database" | "/database/lifecycle-catalog" | "/database/lifecycle-atom-path"
    ) || !state.admission.permits(path, caller, authorization, body)
    {
        return (
            403,
            json!({"error":{"code":"database_grant_denied","message":"Database grant denied"}}),
        );
    }
    match path {
        "/database" => (200, results::operation(state, body)),
        "/database/lifecycle-catalog" => lifecycle::catalog(state, body),
        "/database/lifecycle-atom-path" => lifecycle::find_atom_path(state, body),
        _ => unreachable!(),
    }
}
fn enable_query_log(
    conn: &Connection,
    socket: &Path,
) -> database::Result<(std::path::PathBuf, fs::File)> {
    let directory = match env::var_os("ANECHOIC_C115_QUERY_LOG_DIR") {
        Some(path) => std::path::PathBuf::from(path),
        None => socket
            .parent()
            .ok_or("Invalid query log directory")?
            .to_owned(),
    };
    let info = fs::symlink_metadata(&directory)?;
    if !directory.is_absolute()
        || !info.is_dir()
        || info.uid() != unsafe { getuid() }
        || info.mode() & 0o077 != 0
        || directory.canonicalize()? != directory
    {
        return Err("Query log directory is unavailable or unsafe".into());
    }
    let path = directory.join(format!("duckdb-query-{}.csv", uuid::Uuid::new_v4()));
    let path_text = path.to_str().ok_or("Invalid query log path")?;
    // DuckDB locks its CSV when it opens the log. Hold the retention lock
    // on a separate file so it cannot conflict with the engine's lock.
    let guard = fs::OpenOptions::new()
        .write(true)
        .create_new(true)
        .mode(0o600)
        .open(path.with_extension("lock"))?;
    if unsafe { flock(guard.as_raw_fd(), 2 | 4) } != 0 {
        return Err(std::io::Error::last_os_error().into());
    }
    fs::OpenOptions::new()
        .write(true)
        .create_new(true)
        .mode(0o600)
        .open(&path)?;
    let escaped = path_text.replace('\'', "''");
    conn.exec(&format!(
        "CALL enable_logging('QueryLog', storage='file', storage_path='{escaped}')"
    ))?;
    Ok((path, guard))
}

fn serve(mut stream: UnixStream, state: Arc<State>) {
    let mut bytes = Vec::new();
    let mut buf = [0; 8192];
    let mut query_event = None;
    let mut stream_handled = false;
    let response = (|| {
        let (end, path, caller, auth, length, accepts_stream) = loop {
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
                    let mut accept = None;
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
                        if h.name.eq_ignore_ascii_case("accept") {
                            if accept.is_some() {
                                return None;
                            }
                            accept = Some(std::str::from_utf8(h.value).ok()?.to_owned());
                        }
                        if h.name.eq_ignore_ascii_case("authorization") {
                            if auth.is_some() {
                                return None;
                            }
                            auth = Some(std::str::from_utf8(h.value).ok()?.to_owned());
                        }
                    }
                    break (end, req.path?.to_owned(), caller, auth, len?, accept.as_deref() == Some("application/x-ndjson"));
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
        if accepts_stream && path == "/database" {
            let body = &bytes[end..end + length];
            if !state.admission.permits(&path, caller.as_deref(), auth.as_deref(), body) {
                return Some((403, json!({"error":{"code":"database_grant_denied","message":"Database grant denied"}})));
            }
            stream_handled = true;
            let result = results::stream_operation(&state, body, &mut stream);
            if let Err(error) = result {
                diagnostic::emit(&diagnostic::response_failure("response_body", 200, &error));
            }
            return None;
        }
        let reply = route(
            &state,
            &path,
            caller.as_deref(),
            auth.as_deref(),
            &bytes[end..end + length],
        );
        if path == "/database" {
            query_event = Some(diagnostic::query_response(&state.instance, &reply));
        }
        Some(reply)
    })()
    .unwrap_or((
        400,
        json!({"error":{"code":"value_error","message":"Invalid request"}}),
    ));
    if stream_handled {
        state.active.fetch_sub(1, Ordering::Release);
        return;
    }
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
    args: Vec<String>,
    phase: &mut &'static str,
    ready: Option<std::sync::mpsc::Sender<()>>,
    database_identity: Option<(u64, u64)>,
    start: Option<std::sync::mpsc::Receiver<()>>,
) -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    if !query_entry(&args) {
        return Err("Expected an owner-supplied read-only query database".into());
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
    let admission = admission::Admission::query_only(&grant, &args[3], socket)?;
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
        if !info.file_type().is_file() || (info.dev(), info.ino()) != expected {
            return Err("Database identity changed before open".into());
        }
    }
    *phase = "database_open";
    let generation = Database::open_read_only(&args[1], &args[5])?;
    if let Some(expected) = database_identity {
        let info = fs::symlink_metadata(db_path)?;
        if !info.file_type().is_file() || (info.dev(), info.ino()) != expected {
            return Err("Database identity changed during open".into());
        }
    }
    let db = Database::open(":memory:", &args[5])?;
    *phase = "database_connect";
    let writer = db.connect()?;
    let r1 = generation.connect()?;
    let r2 = generation.connect()?;
    *phase = "extension_load";
    for conn in [&writer, &r1, &r2] {
        conn.exec("LOAD duckpgq")?;
        conn.exec("SET active_grammar_extensions = ['duckpgq']")?;
    }
    *phase = "database_initialize";
    let (_, query_log_guard) = enable_query_log(&r1, socket)?;
    writer.exec("SET enable_external_access = false")?;
    writer.exec("SET autoinstall_known_extensions = false")?;
    writer.exec("SET autoload_known_extensions = false")?;
    writer.exec("SET lock_configuration = true")?;
    r1.exec("SET enable_external_access = false")?;
    r1.exec("SET autoinstall_known_extensions = false")?;
    r1.exec("SET autoload_known_extensions = false")?;
    r1.exec("SET lock_configuration = true")?;
    writer.exec("CREATE SCHEMA IF NOT EXISTS workbench_results")?;
    writer.exec("CREATE SCHEMA IF NOT EXISTS c115_private")?;
    results::init(&writer)?;
    let result_ttl = match env::var("C115_RESULT_TTL_SECONDS") {
        Ok(value) => Duration::from_secs(value.parse()?),
        Err(env::VarError::NotPresent) => Duration::from_secs(3600),
        Err(error) => return Err(error.into()),
    };
    let state = Arc::new(State {
        writer: Mutex::new(writer),
        readers: vec![Mutex::new(r1), Mutex::new(r2)],
        next: AtomicUsize::new(0),
        active: AtomicUsize::new(0),
        instance: args[3].clone(),
        fixture_directory: Some(parent.to_owned()),
        result_ttl,
        admission,
        _database: db,
        _generation_database: Some(generation),
        results: Mutex::new(std::collections::HashMap::new()),
        _query_log_guard: Some(query_log_guard),
    });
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

    #[test]
    fn engine_query_log_records_query_in_private_file() {
        let dir = tempfile::tempdir().unwrap();
        fs::set_permissions(dir.path(), fs::Permissions::from_mode(0o700)).unwrap();
        let socket = dir.path().canonicalize().unwrap().join("query.sock");
        let log;
        {
            let database = dir.path().join("project.duckdb");
            let path = database.to_str().unwrap();
            drop(Database::open(path, "").unwrap());
            let db = Database::open_read_only(path, "").unwrap();
            let conn = db.connect().unwrap();
            let (path, guard) = enable_query_log(&conn, &socket).unwrap();
            log = path;
            conn.exec("SET enable_external_access=false").unwrap();
            conn.exec("SET lock_configuration=true").unwrap();
            conn.exec("SELECT 873512 AS query_log_probe").unwrap();
            drop(guard);
        }
        let text = fs::read_to_string(&log).unwrap();
        assert!(text.contains("SELECT 873512 AS query_log_probe"));
        assert_eq!(
            fs::metadata(log).unwrap().permissions().mode() & 0o777,
            0o600
        );
    }

    #[test]
    fn query_stream_uses_one_scoped_http_response() {
        let dir = tempfile::tempdir().unwrap();
        fs::set_permissions(dir.path(), fs::Permissions::from_mode(0o700)).unwrap();
        let path = dir.path().canonicalize().unwrap().join("generation.duckdb");
        {
            let db = Database::open(path.to_str().unwrap(), "").unwrap();
            db.connect()
                .unwrap()
                .exec(
                    "CREATE TABLE atoms (reference VARCHAR); INSERT INTO atoms VALUES ('A'), ('B')",
                )
                .unwrap();
        }
        let generation = Database::open_read_only(path.to_str().unwrap(), "").unwrap();
        let scratch = Database::open(":memory:", "").unwrap();
        let reader = generation.connect().unwrap();
        reader.exec("SET enable_external_access=false; SET autoload_known_extensions=false; SET lock_configuration=true").unwrap();
        let grant = json!({"instance_id":"test", "grants":[{"component":"C45", "token":"x".repeat(32), "operations":["run"]}]}).to_string();
        let admission =
            admission::Admission::query_only(&grant, "test", &dir.path().join("socket")).unwrap();
        let state = Arc::new(State {
            writer: Mutex::new(scratch.connect().unwrap()),
            readers: vec![Mutex::new(reader)],
            next: AtomicUsize::new(0),
            active: AtomicUsize::new(0),
            instance: "test".into(),
            fixture_directory: None,
            result_ttl: Duration::from_secs(60),
            admission,
            _database: scratch,
            _generation_database: Some(generation),
            results: Mutex::new(std::collections::HashMap::new()),
            _query_log_guard: None,
        });
        let call = |sql: &str, token: &str| {
            let body = json!({"instance_id":"test", "operation":"run", "args":[sql], "kwargs":{"result_delivery":"inline"}}).to_string();
            let (mut client, server) = UnixStream::pair().unwrap();
            let state = Arc::clone(&state);
            state.active.fetch_add(1, Ordering::Relaxed);
            let worker = thread::spawn(move || serve(server, state));
            write!(client, "POST /database HTTP/1.1\r\nContent-Length: {}\r\nAccept: application/x-ndjson\r\nX-Anechoic-Component: C45\r\nAuthorization: Bearer {}\r\n\r\n{}", body.len(), token, body).unwrap();
            let mut response = String::new();
            client.read_to_string(&mut response).unwrap();
            worker.join().unwrap();
            response
        };
        let response = call(
            "SELECT reference FROM atoms ORDER BY reference",
            &"x".repeat(32),
        );
        let (header, body) = response.split_once("\r\n\r\n").unwrap();
        assert!(header.contains("application/x-ndjson"));
        let frames: Vec<Value> = body
            .lines()
            .map(|line| serde_json::from_str(line).unwrap())
            .collect();
        assert_eq!(frames[1], json!({"type":"row", "values":["A"]}));
        assert_eq!(frames[2], json!({"type":"row", "values":["B"]}));
        assert_eq!(frames[3], json!({"type":"done", "row_count":2}));
        let denied = call("INSERT INTO atoms VALUES ('C')", &"x".repeat(32));
        assert!(denied.contains("query_error"));
        assert!(!denied.contains("\"type\":\"done\""));
        let foreign = call("SELECT 1", &"y".repeat(32));
        assert!(foreign.starts_with("HTTP/1.1 403"));
        let timestamps = call(
            "SELECT TIMESTAMP_NS '2025-01-02 03:04:05.123456789', TIMESTAMP_NS '1969-12-31 23:59:59.999999999', TIMESTAMP '2025-01-02 03:04:05.123456', TIMESTAMP_MS '2025-01-02 03:04:05.123'",
            &"x".repeat(32),
        );
        let timestamp_frames: Vec<Value> = timestamps
            .split_once("\r\n\r\n")
            .unwrap()
            .1
            .lines()
            .map(|line| serde_json::from_str(line).unwrap())
            .collect();
        assert_eq!(
            timestamp_frames[1]["values"],
            json!([
                "2025-01-02T03:04:05.123456789",
                "1969-12-31T23:59:59.999999999",
                "2025-01-02T03:04:05.123456",
                "2025-01-02T03:04:05.123000"
            ])
        );
        assert_eq!(timestamp_frames[2]["type"], "done");
        struct ClosedAfterRow {
            bytes: Vec<u8>,
            closed: bool,
            attempts_after_error: usize,
        }
        impl std::io::Write for ClosedAfterRow {
            fn write(&mut self, bytes: &[u8]) -> std::io::Result<usize> {
                if self.closed {
                    self.attempts_after_error += 1;
                    return Err(std::io::ErrorKind::BrokenPipe.into());
                }
                self.bytes.extend_from_slice(bytes);
                if self
                    .bytes
                    .windows(b"\"type\":\"row\"".len())
                    .any(|part| part == b"\"type\":\"row\"")
                {
                    self.closed = true;
                }
                Ok(bytes.len())
            }
            fn flush(&mut self) -> std::io::Result<()> {
                Ok(())
            }
        }
        let mut closed = ClosedAfterRow {
            bytes: Vec::new(),
            closed: false,
            attempts_after_error: 0,
        };
        let request = json!({"instance_id":"test", "operation":"run", "args":["SELECT i FROM range(10000) AS t(i)"], "kwargs":{"result_delivery":"inline"}}).to_string();
        assert!(results::stream_operation(&state, request.as_bytes(), &mut closed).is_err());
        assert_eq!(closed.attempts_after_error, 1);
        let after_close = call("SELECT 42", &"x".repeat(32));
        assert!(after_close.contains("\"row_count\":1"));
        assert!(state.results.lock().unwrap().is_empty());
        assert_eq!(state.active.load(Ordering::Relaxed), 0);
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
        let state = State {
            writer: Mutex::new(writer),
            readers: vec![Mutex::new(generation.connect().unwrap())],
            next: AtomicUsize::new(0),
            active: AtomicUsize::new(0),
            instance: "test".into(),
            fixture_directory: None,
            result_ttl: Duration::from_secs(3600),
            admission,
            _database: scratch,
            _generation_database: Some(generation),
            results: Mutex::new(std::collections::HashMap::new()),
            _query_log_guard: None,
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
        let lookup = json!({"instance_id":"test", "catalog_generation":"a".repeat(64),
            "atom_id":"AN-S-001", "version":1, "draft":false})
        .to_string();
        let found = route(
            &state,
            "/database/lifecycle-atom-path",
            Some("C111"),
            Some(&lifecycle_auth),
            lookup.as_bytes(),
        );
        assert_eq!(
            found.1["result"]["rows"],
            json!([["a".repeat(64), "AN-S-001.md"]])
        );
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
    }
}
