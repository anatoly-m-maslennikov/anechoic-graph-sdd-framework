//! EP2: issue an existing-only native database connection.
use super::lifecycle::{State, Reply, failure};
#[cfg(feature = "c202-native-open")]
use super::{lifecycle::IssuedHandle, native};
#[cfg(feature = "c202-native-open")]
use serde_json::json;

pub(super) fn open_database(state: &mut State, caller: Option<&str>, bearer: Option<&str>, body: &[u8]) -> Reply {
    let (call, binding) = match state.admit_call("open_database", caller, bearer, body) {
        Ok(admitted) => admitted,
        Err(reply) => return reply,
    };
    let id = call.invocation_id.as_str();
    #[cfg(feature = "c202-native-open")]
    {
        let mode = if call.mode.as_deref() == Some("RO") { native::Mode::Ro } else { native::Mode::Rw };
        match state.registry.open_existing(&native::DuckDbExistingOpen, &binding.path, "", mode) {
            Ok(handle) => {
                let issued = state.issued.entry(binding.authority_ref.clone())
                    .or_insert_with(|| IssuedHandle { connection_id: uuid::Uuid::new_v4().to_string(), native: handle.clone() });
                if issued.native != handle {
                    return failure(503, "Service Unavailable", "database_unavailable", "Database connection changed", Some(id));
                }
                let connection_id = &issued.connection_id;
                (200, "OK", json!({"invocation_id":id,"database":call.database,"storage_id":call.storage_id,
                    "project":call.project,"runtime":call.runtime,"instance_id":call.instance_id,
                    "original_component":call.original_component,"connection_id":connection_id,"mode":call.mode}))
            }
            Err(error) if error.downcast_ref::<std::io::Error>().is_some_and(|e| e.kind() == std::io::ErrorKind::NotFound) =>
                failure(404, "Not Found", "database_missing", "Database missing", Some(id)),
            Err(_) => failure(503, "Service Unavailable", "database_unavailable", "Database open unavailable", Some(id)),
        }
    }
    #[cfg(not(feature = "c202-native-open"))]
    {
        let _ = binding.path;
        failure(503, "Service Unavailable", "native_open_unavailable", "Native existing-only open is required", Some(id))
    }
}
