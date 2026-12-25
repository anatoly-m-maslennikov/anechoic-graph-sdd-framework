use crate::State;
use serde::Deserialize;
use serde_json::{Value, json};
type Reply = (u16, Value);
fn invalid() -> Reply {
    (
        400,
        json!({"error":{"code":"value_error","message":"Invalid typed publication request"}}),
    )
}
fn denied() -> Reply {
    (
        403,
        json!({"error":{"code":"database_grant_denied","message":"Database grant denied"}}),
    )
}
fn unavailable() -> Reply {
    (
        503,
        json!({"error":{"code":"workbench_unavailable","message":"Workbench unavailable"}}),
    )
}
fn valid_digest(value: &str) -> bool {
    value.len() == 64
        && value
            .bytes()
            .all(|c| c.is_ascii_digit() || (b'a'..=b'f').contains(&c))
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct CatalogRequest {
    instance_id: String,
}

pub(crate) fn catalog(state: &State, body: &[u8]) -> Reply {
    let Ok(request) = serde_json::from_slice::<CatalogRequest>(body) else {
        return invalid();
    };
    if request.instance_id != state.instance {
        return denied();
    }
    state
        .read_snapshot(|conn| {
            let rows = conn.read_in_transaction(
                "SELECT g.id, g.model, g.structure,
             COALESCE((SELECT to_json(list(struct_pack(
               component_id := component_id, parent := parent, source_path := source_path,
               fields := fields, extra := component_extra, ref := ref, sha256 := sha256)
               ORDER BY component_id))::VARCHAR FROM main.mrt_project_structure), '[]')
             FROM main.int_lifecycle_generation g",
            )?;
            if rows.len() != 1 {
                return Err("One committed lifecycle generation is required".into());
            }
            Ok((200, json!({"result":{"rows":rows}})))
        })
        .unwrap_or_else(|_| unavailable())
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Lookup {
    instance_id: String,
    catalog_generation: String,
    atom_id: String,
    version: Option<u64>,
    #[serde(default)]
    draft: bool,
}

pub(crate) fn find_atom_path(state: &State, body: &[u8]) -> Reply {
    let Ok(request) = serde_json::from_slice::<Lookup>(body) else {
        return invalid();
    };
    if request.instance_id != state.instance {
        return denied();
    }
    let id = request.atom_id.split('-').collect::<Vec<_>>();
    if !matches!(id.as_slice(), [prefix, "S" | "T", number]
        if prefix.as_bytes().first().is_some_and(u8::is_ascii_uppercase)
        && prefix.bytes().all(|c| c.is_ascii_uppercase() || c.is_ascii_digit())
        && !number.is_empty() && number.bytes().all(|c| c.is_ascii_digit()))
        || request.version == Some(0)
        || (request.draft && request.version.is_none())
        || !valid_digest(&request.catalog_generation)
    {
        return invalid();
    }
    state.read_snapshot(|conn| {
        if conn.read_in_transaction("SELECT id FROM main.int_lifecycle_generation")?
            != vec![vec![json!(request.catalog_generation)]]
        {
            return Ok((200, json!({"result":{"rows":[]}})));
        }
        let exact = request.version.map(|version| format!("{}@{version}{}", request.atom_id,
            if request.draft { "-draft" } else { "" }));
        let rows = conn.read_params_in_transaction(
            "SELECT g.id, CASE WHEN a.relative_path = '.' THEN a.filename
                ELSE a.relative_path || '/' || a.filename END
             FROM main.int_lifecycle_generation g, main.atoms a
             JOIN main.native_references n ON a.reference = n.reference
             WHERE split_part(n.exact_ref, '@', 1) = ?
               AND CASE WHEN ?::VARCHAR IS NULL THEN a.status_group = 'Current' ELSE n.exact_ref = ? END
             LIMIT 2",
            &[json!(request.atom_id), json!(exact), json!(exact)],
        )?;
        Ok((200, json!({"result":{"rows": if rows.len() == 1 { rows } else { vec![] }}})))
    }).unwrap_or_else(|_| unavailable())
}
