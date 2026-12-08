use std::path::Path;

use super::{header::Value, scalar::Issue};

const REQUIRED: Issue = "invalid Active Tier -1 Project Manifest header";

pub(super) fn manifest_id<'a>(
    metadata: &'a Value,
    file: &Path,
) -> Result<&'a str, Issue> {
    let context = metadata.get("context").ok_or(REQUIRED)?;
    let state = metadata.get("state").ok_or(REQUIRED)?;
    if context.get("template").and_then(Value::text)
        != Some("project_manifest")
        || state.get("status").and_then(Value::text) != Some("active")
        || !state.get("version").is_some_and(Value::positive_integer)
    {
        return Err(REQUIRED);
    }
    let native = ["atom_family", "atom_id", "structure", "container"]
        .iter()
        .any(|key| metadata.get(key).is_some());
    let structure = if native {
        native_structure(metadata, context, state)?
    } else {
        context
    };
    let container = structure
        .get("container")
        .and_then(Value::mapping)
        .ok_or(REQUIRED)?;
    if structure.get("tier").and_then(Value::integer) != Some(-1)
        || container.len() != 1
        || !nonempty_text(container.get("component"))
    {
        return Err(REQUIRED);
    }
    if native {
        return metadata.identity()?.ok_or(REQUIRED);
    }
    let id = metadata
        .get("identity")
        .and_then(|identity| identity.get("atom_id"))
        .and_then(Value::text)
        .ok_or(REQUIRED)?;
    let prefix = format!("{id}-");
    if !file.file_name().is_some_and(|name| {
        name.as_encoded_bytes().starts_with(prefix.as_bytes())
    }) {
        return Err("Project Manifest filename contradicts its Atom ID");
    }
    Ok(id)
}

fn native_structure<'a>(
    metadata: &'a Value,
    context: &Value,
    state: &Value,
) -> Result<&'a Value, Issue> {
    let keys = [
        "atom_family",
        "atom_id",
        "concern",
        "structure",
        "container",
        "tier",
        "context",
        "relations",
        "state",
    ];
    if metadata.get("atom_family").and_then(Value::text) != Some("SPEC")
        || !metadata.mapping().is_some_and(|fields| {
            fields.keys().all(|key| keys.contains(&key.as_str()))
        })
        || !context.mapping().is_some_and(|fields| {
            fields.iter().all(|(key, value)| {
                matches!(key.as_str(), "template" | "viewpoint")
                    && nonempty_text(Some(value))
            })
        })
        || !state.mapping().is_some_and(|fields| fields.len() == 3)
        || !state.get("updated_at").is_some_and(Value::is_datetime)
        || !valid_concern(metadata.get("concern"))
        || !valid_relations(metadata.get("relations"))
    {
        return Err(REQUIRED);
    }
    if let Some(structure) = metadata.get("structure") {
        if metadata.get("tier").is_some()
            || metadata.get("container").is_some()
            || !structure.mapping().is_some_and(|fields| fields.len() == 2)
        {
            return Err(REQUIRED);
        }
        return Ok(structure);
    }
    Ok(metadata)
}

fn nonempty_text(value: Option<&Value>) -> bool {
    value
        .and_then(Value::text)
        .is_some_and(|text| !text.trim().is_empty())
}

fn valid_concern(value: Option<&Value>) -> bool {
    value.is_none_or(|value| {
        value.mapping().is_some_and(|fields| {
            fields.len() == 3
                && ["subject", "path", "relation"]
                    .iter()
                    .all(|key| nonempty_text(value.get(key)))
        })
    })
}

fn valid_relations(value: Option<&Value>) -> bool {
    value.is_none_or(|value| {
        value.mapping().is_some_and(|fields| !fields.is_empty() && fields.iter().all(|(name, targets)| {
            !name.trim().is_empty() && matches!(targets, Value::Sequence(targets)
                if !targets.is_empty() && targets.iter().all(|target| nonempty_text(Some(target))))
        }))
    })
}
