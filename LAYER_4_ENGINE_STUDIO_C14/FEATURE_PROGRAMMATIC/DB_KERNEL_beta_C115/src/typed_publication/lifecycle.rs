use super::{Binding, Reply, denied, invalid, unavailable};
use crate::{
    State,
    database::{Connection, Result},
};
use serde::Deserialize;
use serde_json::{Value, json};
use std::collections::BTreeMap;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Catalog {
    model: String,
    structure: String,
    modules: BTreeMap<String, String>,
}

pub(super) fn publish(conn: &Connection, pin: &Binding, input: &Catalog) -> Result<String> {
    let sha256 = |text: &str| -> Result<String> {
        let rows = conn.read_params_in_transaction("SELECT sha256(?)", &[json!(text)])?;
        Ok(rows[0][0]
            .as_str()
            .ok_or("Missing catalog digest")?
            .to_owned())
    };
    if sha256(&input.model)? != pin.model_pin.2 || sha256(&input.structure)? != pin.structure_sha256
    {
        return Err("Lifecycle catalog content differs from the Runtime pin".into());
    }
    let mut model: Value = serde_json::from_str(&input.model)?;
    let structure: Value = serde_json::from_str(&input.structure)?;
    let project = &structure["project"];
    if model["model_sha256"] != pin.model_pin.1
        || structure["model_sha256"] != pin.model_pin.1
        || project["ref"] != pin.selection.manifest_ref
        || project["sha256"] != pin.selection.manifest_sha256
    {
        return Err("Lifecycle catalog differs from admitted Project, Manifest or Model".into());
    }
    if model.get("module_sources").is_none() {
        let modules = model["modules"]
            .as_object()
            .ok_or("Lifecycle Model modules unavailable")?;
        if modules.len() != input.modules.len() {
            return Err("Lifecycle Model module set differs".into());
        }
        for (name, source) in &input.modules {
            if !name.ends_with(".py")
                || name.contains(['/', '\\', '\0'])
                || modules.get(name).and_then(Value::as_str) != Some(&sha256(source)?)
            {
                return Err("Lifecycle Model module differs".into());
            }
        }
        model["module_sources"] = json!(input.modules);
    } else if !input.modules.is_empty() || !model["module_sources"].is_object() {
        return Err("Invalid embedded Model modules".into());
    }

    let generation = sha256(&format!("{}{}", pin.model_pin.2, input.structure))?;
    conn.exec("CREATE SCHEMA IF NOT EXISTS ontology; CREATE SCHEMA IF NOT EXISTS mrt;
        CREATE TABLE IF NOT EXISTS ontology.applicable_model(
            id VARCHAR NOT NULL, model VARCHAR NOT NULL, structure VARCHAR NOT NULL,
            instance_id VARCHAR PRIMARY KEY, manifest_ref VARCHAR NOT NULL,
            manifest_sha256 VARCHAR NOT NULL, model_sha256 VARCHAR NOT NULL);
        CREATE TABLE IF NOT EXISTS mrt.project_structure(
            component_id VARCHAR PRIMARY KEY, parent VARCHAR, source_path VARCHAR, fields VARCHAR,
            component_extra VARCHAR, ref VARCHAR NOT NULL, sha256 VARCHAR NOT NULL, generation VARCHAR NOT NULL)")?;
    let prior =
        conn.read_in_transaction("SELECT id, instance_id FROM ontology.applicable_model")?;
    if !prior.is_empty() && prior != vec![vec![json!(generation), json!(pin.selection.instance_id)]]
    {
        return Err("Existing lifecycle catalog differs from admitted startup binding".into());
    }
    conn.exec("DELETE FROM ontology.applicable_model; DELETE FROM mrt.project_structure")?;
    conn.execute_write(
        "INSERT INTO ontology.applicable_model VALUES (?, ?, ?, ?, ?, ?, ?)",
        &[
            json!(generation),
            json!(model.to_string()),
            json!(input.structure),
            json!(pin.selection.instance_id),
            json!(pin.selection.manifest_ref),
            json!(pin.selection.manifest_sha256),
            json!(pin.model_pin.1),
        ],
    )?;

    let components = structure["components"]
        .as_object()
        .ok_or("Lifecycle Structure components unavailable")?;
    for (id, component) in std::iter::once(("C00", project)).chain(
        components
            .iter()
            .map(|(id, component)| (id.as_str(), component)),
    ) {
        let component_ref = component["ref"]
            .as_str()
            .filter(|value| !value.is_empty())
            .ok_or("Invalid Structure component reference")?;
        let digest = component["sha256"]
            .as_str()
            .filter(|value| crate::atom_capture::valid_digest(value))
            .ok_or("Invalid Structure component digest")?;
        if !id
            .strip_prefix('C')
            .is_some_and(|digits| !digits.is_empty() && digits.bytes().all(|c| c.is_ascii_digit()))
        {
            return Err("Invalid Structure component ID".into());
        }
        let mut extra = json!({"spec_directory":component["spec_directory"]});
        if let Some(directory) = component.get("intended_spec_directory") {
            extra["intended_spec_directory"] = directory.clone();
        }
        let empty = json!({});
        let fields = component.get("fields").unwrap_or(&empty);
        conn.execute_write(
            "INSERT INTO mrt.project_structure VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            &[
                json!(id),
                component["parent"].clone(),
                component["source_path"].clone(),
                json!(fields.to_string()),
                json!(extra.to_string()),
                json!(component_ref),
                json!(digest),
                json!(generation),
            ],
        )?;
    }
    conn.exec(
        "CREATE OR REPLACE VIEW main.int_lifecycle_generation AS
        SELECT id, model, structure FROM ontology.applicable_model;
        CREATE OR REPLACE VIEW main.mrt_project_structure AS
        SELECT component_id, parent, source_path, fields, component_extra, ref, sha256
        FROM mrt.project_structure",
    )?;
    Ok(generation)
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
        || !crate::atom_capture::valid_digest(&request.catalog_generation)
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
