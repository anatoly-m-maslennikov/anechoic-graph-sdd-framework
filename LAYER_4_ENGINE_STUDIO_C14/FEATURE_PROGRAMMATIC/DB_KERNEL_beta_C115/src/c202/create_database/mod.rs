//! EP1: create an admitted database without replacing an existing destination.
use super::{lifecycle::{State, Reply, failure}, native};
use serde_json::json;

pub(super) fn create_database(state: &mut State, caller: Option<&str>, bearer: Option<&str>, body: &[u8]) -> Reply {
    let (call, binding) = match state.admit_call("create_database", caller, bearer, body) {
        Ok(admitted) => admitted,
        Err(reply) => return reply,
    };
    let id = call.invocation_id.as_str();
    let receipt = json!({"invocation_id":id,"database":call.database,"server_instance":state.server_instance});
    // No retry on an existing destination, including one confirmed by a
    // previous create whose scratch cleanup failed.
    match native::create_exclusive(&binding.path, "") {
        Ok(native::CreateOutcome::Created) => (200, "OK", receipt),
        Ok(native::CreateOutcome::CreatedCleanupFailed) => {
            let mut reply = failure(500, "Internal Server Error", "create_cleanup_failed", "Database created; scratch cleanup failed", Some(id));
            reply.2["error"]["receipt"] = receipt;
            reply
        }
        Err(error) if error.downcast_ref::<std::io::Error>().is_some_and(|e| e.kind() == std::io::ErrorKind::AlreadyExists) =>
            failure(409, "Conflict", "database_exists", "Database already exists", Some(id)),
        Err(_) => failure(503, "Service Unavailable", "database_unavailable", "Database creation unavailable", Some(id)),
    }
}
