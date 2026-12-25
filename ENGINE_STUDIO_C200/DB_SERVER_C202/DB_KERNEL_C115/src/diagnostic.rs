//! Bounded, content-free diagnostics for the owned kernel process.
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{error::Error, io::Write};

fn cause(error: &(dyn Error + 'static)) -> &'static str {
    if let Some(error) = error.downcast_ref::<std::io::Error>() {
        match error.kind() {
            std::io::ErrorKind::NotFound => "io_not_found",
            std::io::ErrorKind::PermissionDenied => "io_permission_denied",
            std::io::ErrorKind::BrokenPipe => "io_broken_pipe",
            std::io::ErrorKind::ConnectionReset => "io_connection_reset",
            std::io::ErrorKind::OutOfMemory => "io_out_of_memory",
            _ => "io_other",
        }
    } else if error.is::<serde_json::Error>() {
        "json_error"
    } else {
        "other_error"
    }
}

pub(crate) fn startup(phase: &'static str, error: &(dyn Error + 'static)) -> Value {
    let mut chain = Vec::new();
    let mut current = Some(error);
    while let Some(item) = current {
        if chain.len() == 4 {
            break;
        }
        chain.push(cause(item));
        current = item.source();
    }
    json!({"component":"C115", "role":"kernel", "pid":std::process::id(), "phase":phase,
        "event":"startup_failure", "causes":chain})
}

pub(crate) fn response_failure(phase: &'static str, status: u16, error: &std::io::Error) -> Value {
    json!({"component":"C115", "role":"kernel", "pid":std::process::id(),
        "event":"response_write_failure", "phase":phase, "http_status":status,
        "class":cause(error), "outcome":"unknown"})
}

pub(crate) fn query_response(instance: &str, reply: &(u16, Value)) -> Value {
    let code = reply
        .1
        .get("error")
        .and_then(|v| v.get("code"))
        .and_then(Value::as_str);
    let class = match (reply.0, code) {
        (403, Some("database_grant_denied")) => "admission_denied",
        (200, Some("value_error")) => "invalid_request",
        (200, Some("query_error")) => "query_error",
        (200, Some("workbench_unavailable")) => "unavailable",
        (200, Some(_)) => "unknown",
        (200, None) if reply.1.get("result").is_some() => "none",
        _ => "unknown",
    };
    let outcome = if class == "none" {
        "success"
    } else if class == "unknown" {
        "unknown"
    } else {
        "refused"
    };
    json!({"component":"C115", "role":"query", "pid":std::process::id(),
        "instance_hash":format!("{:x}", Sha256::digest(instance.as_bytes())),
        "event":"database_response", "class":class, "outcome":outcome})
}

fn emit_to(writer: &mut impl Write, record: &Value) {
    let _ = writeln!(writer, "{record}");
}

pub(crate) fn emit(record: &Value) {
    emit_to(&mut std::io::stderr().lock(), record);
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn startup_diagnostic_redacts_error_details() {
        let error = std::io::Error::new(std::io::ErrorKind::PermissionDenied, "/secret");
        let event = startup("database_open", &error).to_string();
        assert!(event.contains("io_permission_denied"));
        assert!(!event.contains("/secret"));
    }

    #[test]
    fn query_diagnostic_excludes_untrusted_values() {
        let response = (
            200,
            json!({"error":{"code":"query_error","message":"SELECT secret FROM /private/path"}}),
        );
        let event = query_response("private-instance", &response);
        assert_eq!(event["class"], "query_error");
        assert_eq!(event["outcome"], "refused");
        let text = event.to_string();
        assert!(!text.contains("secret"));
        assert!(!text.contains("/private/path"));
        assert!(!text.contains("private-instance"));
        assert_eq!(
            query_response(
                "x",
                &(403, json!({"error":{"code":"database_grant_denied"}}))
            )["class"],
            "admission_denied"
        );
        assert_eq!(
            query_response("x", &(200, json!({"result":{}})))["outcome"],
            "success"
        );
        assert_eq!(query_response("x", &(200, json!({})))["outcome"], "unknown");
        assert_eq!(
            query_response("x", &(500, json!({"error":{"code":"query_error"}})))["outcome"],
            "unknown"
        );
    }
}
