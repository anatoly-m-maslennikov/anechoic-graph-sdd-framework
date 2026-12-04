//! Bounded, content-free diagnostics for the owned kernel process.
#[path = "diagnostic_messages.rs"]
mod messages;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{error::Error, io::Write};
use uuid::Uuid;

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

pub(crate) fn publication(
    operation: &'static str,
    phase: &'static str,
    generation: Option<Uuid>,
    reply: &(u16, Value),
    trace: &crate::database::TransactionTrace,
) -> Option<Value> {
    if phase == "stage" && reply.0 == 200 {
        return None;
    }
    let generation = generation.map(|id| id.to_string());
    let class = match reply
        .1
        .get("error")
        .and_then(|v| v.get("code"))
        .and_then(Value::as_str)
    {
        Some("value_error") => "value_error",
        Some("database_grant_denied") => "database_grant_denied",
        Some("publication_state_conflict") => "publication_state_conflict",
        Some("stale_projection_basis") => "stale_projection_basis",
        Some("workbench_unavailable") => "workbench_unavailable",
        _ if reply.0 == 200 => "none",
        _ => "unclassified_error",
    };
    let outcome = if reply.0 == 200 {
        "response_success"
    } else {
        "unknown"
    };
    let detail = match reply
        .1
        .get("error")
        .and_then(|value| value.get("message"))
        .and_then(Value::as_str)
    {
        Some("read result exceeds limit") => "read_result_limit",
        Some("native projection scan requires a streaming result") => "internal_scan_not_streaming",
        Some("database operation failed") => "database_operation_failed",
        Some("Atom delta has incomplete or conflicting carrier dispositions") => {
            "delta_dispositions"
        }
        Some("Capture delta differs from the requested scopes") => "delta_scope",
        Some("Atom delta cannot replace a different admission identity") => "delta_identity",
        Some("Atom capture lacks the Manifest version witness") => "delta_manifest_witness",
        Some("Atom delta requires matching Archive placement") => "delta_archive_placement",
        Some(message)
            if operation == "atom_publication" && messages::ATOM_FAILURES.contains(&message) =>
        {
            message
        }
        Some(_) => "unclassified",
        None => "none",
    };
    Some(
        json!({"component":"C115", "role":"kernel", "pid":std::process::id(), "event":"publication_response",
        "operation":operation, "phase":phase, "generation":generation,
        "http_status":reply.0, "class":class, "detail":detail, "outcome":outcome,
        "commit":trace.commit, "rollback":trace.rollback,
        "writer_poisoned":trace.writer_poisoned}),
    )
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
    fn diagnostics_are_bounded_and_do_not_emit_input() {
        let id = "de8b0ab3-7e73-4faa-8133-49ae0254b05f";
        let reply = (
            400,
            json!({"error":{"code":"value_error","message":"secret /private/file"}}),
        );
        let event = publication(
            "atom_publication",
            "commit",
            Uuid::parse_str(id).ok(),
            &reply,
            &Default::default(),
        )
        .unwrap();
        assert_eq!(event["generation"], id);
        assert_eq!(event["outcome"], "unknown");
        assert_eq!(event["detail"], "unclassified");
        let mut output = Vec::new();
        emit_to(&mut output, &event);
        assert!(output.len() < 1024);
        assert_eq!(serde_json::from_slice::<Value>(&output).unwrap(), event);
        let text = String::from_utf8(output).unwrap();
        for forbidden in ["TOKEN", "PRIVATE", "/private/file", "secret"] {
            assert!(!text.contains(forbidden));
        }
        assert!(
            publication(
                "atom_publication",
                "stage",
                None,
                &(200, json!({})),
                &Default::default()
            )
            .is_none()
        );
        let foreign = publication(
            "atom_publication",
            "seal",
            None,
            &reply,
            &Default::default(),
        )
        .unwrap();
        assert!(foreign["generation"].is_null());
        struct Broken;
        impl std::io::Write for Broken {
            fn write(&mut self, _: &[u8]) -> std::io::Result<usize> {
                Err(std::io::ErrorKind::BrokenPipe.into())
            }
            fn flush(&mut self) -> std::io::Result<()> {
                Ok(())
            }
        }
        emit_to(&mut Broken, &event);
        let err = std::io::Error::new(std::io::ErrorKind::PermissionDenied, "/secret");
        let startup = startup("database_open", &err).to_string();
        assert!(startup.contains("io_permission_denied"));
        assert!(!startup.contains("/secret"));
    }

    #[test]
    fn known_publication_failure_has_only_a_static_detail() {
        let reply = (
            400,
            json!({"error":{"code":"value_error", "message":"read result exceeds limit"}}),
        );
        let event = publication(
            "atom_publication",
            "commit",
            None,
            &reply,
            &Default::default(),
        )
        .unwrap();
        assert_eq!(event["detail"], "read_result_limit");
        assert_eq!(event["outcome"], "unknown");
        let reply = (
            400,
            json!({"error":{"code":"value_error", "message":"Capture delta contains an unaddressed change"}}),
        );
        let event = publication(
            "atom_publication",
            "commit",
            None,
            &reply,
            &Default::default(),
        )
        .unwrap();
        assert_eq!(
            event["detail"],
            "Capture delta contains an unaddressed change"
        );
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
