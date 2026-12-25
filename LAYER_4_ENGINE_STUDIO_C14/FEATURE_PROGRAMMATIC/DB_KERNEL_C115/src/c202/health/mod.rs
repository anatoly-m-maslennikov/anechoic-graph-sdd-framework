//! EP4: authenticated readiness response after the transport's admission checks.
use serde_json::{Value, json};

pub(super) fn health(payload: &[u8], server_instance: &str) -> Option<(u16, &'static str, Value)> {
    let body: Value = serde_json::from_slice(payload).ok()?;
    if body.as_object().is_none_or(|fields| !fields.is_empty()) {
        return None;
    }
    Some((200, "OK", json!({"ready":true,"server_instance":server_instance})))
}
