//! Opt-in Programmatic Beta DB Server (C202), separate from the C115 query routes.
mod lifecycle;
mod native;
mod create_database;
mod open_database;
mod execute_query;
mod health;
use crate::database::C202_REPLY_LIMIT;
use serde_json::{Value, json};
use std::{
    env, fs,
    io::{self, Read},
    os::unix::{
        fs::MetadataExt,
        net::{UnixListener, UnixStream},
    },
    path::Path,
    time::Duration,
};

const CONTROL_LIMIT: usize = 4096;
const EXECUTE_LIMIT: usize = 256 * 1024;

pub(super) fn run(args: &[String]) -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    let (socket, grants) = match args {
        [socket] => (socket, None),
        [socket, grants] => (socket, Some(grants)),
        _ => return Err("Usage: --c202 <absolute-private-unix-socket-path> [grants.json]".into()),
    };
    if grants.is_some() && !cfg!(feature = "c202-native-open") {
        return Err("C202 lifecycle requires the c202-native-open feature".into());
    }
    let mut lifecycle = grants.map(|file| lifecycle::State::load(Path::new(file))).transpose()?;
    let server_instance = lifecycle.as_ref().map(|state| state.server_instance().to_owned())
        .unwrap_or_else(|| uuid::Uuid::new_v4().to_string());
    let path = Path::new(socket);
    let parent = path.parent().ok_or("C202 socket directory is required")?;
    if !path.is_absolute() || path.file_name().is_none() {
        return Err("C202 socket path must be absolute".into());
    }
    let directory = fs::symlink_metadata(parent)?;
    if !directory.is_dir()
        || directory.uid() != unsafe { super::getuid() }
        || directory.mode() & 0o077 != 0
    {
        return Err("C202 socket directory must be private and owned by the server user".into());
    }
    let token = env::var("ANECHOIC_C202_RUNTIME_TOKEN")?;
    if token.len() < 32
        || !token.bytes().all(|b| b.is_ascii_alphanumeric() || b"-_".contains(&b))
    {
        return Err("Invalid C202 runtime token".into());
    }

    // An owner-supplied fresh run directory contains this socket. Never unlink
    // a pre-existing path to claim it, and do not open a database to start up.
    let listener = UnixListener::bind(path)?;
    for stream in listener.incoming() {
        match stream {
            Ok(stream) => {
                let _ = serve(stream, &token, &server_instance, lifecycle.as_mut());
            }
            Err(error) if error.kind() == io::ErrorKind::Interrupted => continue,
            Err(error) => return Err(error.into()),
        }
    }
    Ok(())
}

fn serve(mut stream: UnixStream, token: &str, server_instance: &str, lifecycle: Option<&mut lifecycle::State>) -> io::Result<()> {
    let timeout = Some(Duration::from_secs(2));
    stream.set_read_timeout(timeout)?;
    stream.set_write_timeout(timeout)?;
    let (mut status, mut reason, mut body) = read_request(&mut stream, token, server_instance, lifecycle).unwrap_or_else(|| {
        (400, "Bad Request", json!({"error":{"code":"invalid_input","message":"Invalid HTTP request"}}))
    });
    let mut encoded = serde_json::to_vec(&body).map_err(io::Error::other)?;
    if encoded.len() > C202_REPLY_LIMIT {
        let outcome = body.get("outcome");
        let transaction = outcome.and_then(|v| v.get("transaction_id")).cloned();
        let connection = outcome.and_then(|v| v.get("connection_id")).cloned();
        let invocation = body.get("invocation_id").cloned();
        status = if transaction.is_some() { 503 } else { 413 };
        reason = if transaction.is_some() { "Service Unavailable" } else { "Content Too Large" };
        body = json!({"error":{"code":if transaction.is_some() { "commit_outcome_unknown" } else { "result_too_large" },
            "message":"Database reply exceeds transport limit; do not retry writes"}});
        if let Some(id) = invocation { body["invocation_id"] = id; }
        if let Some(id) = transaction { body["error"]["transaction_id"] = id; }
        if let Some(id) = connection { body["error"]["connection_id"] = id; }
        encoded = serde_json::to_vec(&body).map_err(io::Error::other)?;
    }
    if let Some((_, error)) = super::write_response(&mut stream, status, reason, &encoded) {
        return Err(error);
    }
    Ok(())
}

fn read_request(stream: &mut UnixStream, token: &str, server_instance: &str, lifecycle: Option<&mut lifecycle::State>) -> Option<(u16, &'static str, Value)> {
    let mut bytes = [0; CONTROL_LIMIT];
    let mut used = 0;
    let (end, length, admitted, route, caller, bearer) = loop {
        let n = stream.read(bytes.get_mut(used..)?).ok()?;
        if n == 0 {
            return None;
        }
        used += n;
        let mut headers = [httparse::EMPTY_HEADER; 32];
        let mut request = httparse::Request::new(&mut headers);
        let httparse::Status::Complete(end) = request.parse(&bytes[..used]).ok()? else {
            continue;
        };
        if request.method != Some("POST") {
            return Some((404, "Not Found", json!({"error":{"code":"endpoint_not_found","message":"Endpoint not found"}})));
        }
        let route = match request.path {
            Some("/health") => "health",
            Some("/create_database") => "create_database",
            Some("/open_database") => "open_database",
            Some("/execute_query") => "execute_query",
            _ => return Some((404, "Not Found", json!({"error":{"code":"endpoint_not_found","message":"Endpoint not found"}}))),
        };
        let (mut length, mut caller, mut bearer) = (None, None, None);
        for header in request.headers {
            if header.name.eq_ignore_ascii_case("transfer-encoding") {
                return None;
            }
            let value = std::str::from_utf8(header.value).ok()?;
            if header.name.eq_ignore_ascii_case("content-length") {
                if length.replace(value.parse::<usize>().ok()?).is_some() {
                    return None;
                }
            } else if header.name.eq_ignore_ascii_case("x-anechoic-component") {
                if caller.replace(value).is_some() {
                    return None;
                }
            } else if header.name.eq_ignore_ascii_case("authorization") {
                if bearer.replace(value).is_some() {
                    return None;
                }
            }
        }
        let admitted = if route == "health" { caller == Some("C201")
            && bearer.and_then(|v| v.strip_prefix("Bearer "))
                .is_some_and(|v| super::admission::equal(v.as_bytes(), token.as_bytes()))
        } else { true };
        break (end, length?, admitted, route, caller.map(str::to_owned), bearer.map(str::to_owned));
    };
    if !admitted {
        return Some((403, "Forbidden", json!({"error":{"code":"database_grant_denied","message":"Database grant denied"}})));
    }
    let total = end.checked_add(length)?;
    if used > total || (route != "execute_query" && total > bytes.len()) {
        return None;
    }
    let mut extended = Vec::new();
    if route == "execute_query" {
        if total > EXECUTE_LIMIT { return Some((413, "Content Too Large", json!({"error":{"code":"invalid_input","message":"Execution request too large"}}))); }
        extended.extend_from_slice(&bytes[..used]);
        extended.resize(total, 0);
        if used < total { stream.read_exact(&mut extended[used..total]).ok()?; }
    } else if used < total {
        stream.read_exact(&mut bytes[used..total]).ok()?;
    }
    let payload = if route == "execute_query" { &extended[end..total] } else { &bytes[end..total] };
    if route != "health" {
        if lifecycle.is_none() {
            if route == "execute_query" {
                let correlation = serde_json::from_slice::<Value>(payload).ok()
                    .and_then(|v| v.get("invocation_id").and_then(Value::as_str).map(str::to_owned));
                let mut reply = json!({"error":{"code":"database_grant_denied","message":"Database operation authority unavailable"}});
                if let Some(id) = correlation { reply["invocation_id"] = json!(id); }
                return Some((403, "Forbidden", reply));
            }
            return Some((404, "Not Found", json!({"error":{"code":"endpoint_not_found","message":"Endpoint not found"}})));
        }
        let bearer = bearer.as_deref().and_then(|v| v.strip_prefix("Bearer "));
        if route == "execute_query" {
            return Some(execute_query::execute_query(lifecycle?, caller.as_deref(), bearer, payload));
        }
        let state = lifecycle?;
        return Some(match route {
            "create_database" => create_database::create_database(state, caller.as_deref(), bearer, payload),
            "open_database" => open_database::open_database(state, caller.as_deref(), bearer, payload),
            _ => unreachable!("validated route"),
        });
    }
    health::health(&bytes[end..total], server_instance)
}
