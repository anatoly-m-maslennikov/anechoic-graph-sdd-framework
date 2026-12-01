use notify::{
    Event, EventKind,
    event::{ModifyKind, RenameMode},
};
use serde_json::json;
use std::path::{Component, Path};
pub(super) fn scoped(
    root: &Path,
    control: &Path,
    path: &Path,
) -> Option<String> {
    let relative = path.strip_prefix(root).ok()?;
    if !path.starts_with(control)
        || !relative
            .components()
            .all(|c| matches!(c, Component::Normal(_)))
    {
        return None;
    }
    let below = path.strip_prefix(control).ok()?;
    if below.starts_with("000_ANECHOIC_framework")
        || relative.iter().any(|part| {
            let name = part.to_string_lossy();
            name == ".env"
                || name.starts_with(".env.")
                || name.ends_with(".env")
                || matches!(name.as_ref(), ".ssh" | ".aws" | ".gnupg")
        })
    {
        return None;
    }
    relative.to_str().map(str::to_owned)
}

pub(super) fn batch(
    root: &Path,
    control: &Path,
    events: impl IntoIterator<Item = Event>,
    lost: bool,
) -> serde_json::Value {
    let mut changes = Vec::new();
    let mut reconcile = lost;
    for event in events {
        if event.kind.is_access() {
            continue;
        }
        if event.need_rescan()
            || event.paths.iter().any(|p| p == root || p == control)
        {
            reconcile = true;
        }
        // Writes can affect admitted carriers through hard links.
        if matches!(event.kind, EventKind::Modify(_)) {
            reconcile = true;
        }
        let paths: Vec<_> = event
            .paths
            .iter()
            .filter_map(|p| scoped(root, control, p))
            .collect();
        if paths.is_empty() {
            continue;
        }
        let kind = match event.kind {
            EventKind::Create(_) => "create",
            EventKind::Remove(_) => "remove",
            EventKind::Modify(ModifyKind::Name(RenameMode::Both)) => {
                "rename_both"
            }
            EventKind::Modify(ModifyKind::Name(RenameMode::From)) => {
                "rename_from"
            }
            EventKind::Modify(ModifyKind::Name(RenameMode::To)) => "rename_to",
            EventKind::Modify(ModifyKind::Name(_)) => "rename",
            EventKind::Modify(_) => "modify",
            _ => "other",
        };
        // Directory moves and ambiguous rename halves require a full source reconciliation.
        if matches!(
            event.kind,
            EventKind::Create(_)
                | EventKind::Remove(_)
                | EventKind::Modify(ModifyKind::Name(_))
                | EventKind::Any
        ) {
            reconcile = true;
        }
        if paths.len() != event.paths.len() {
            reconcile = true;
        }
        changes.push(json!({"kind": kind, "paths": paths}));
    }
    json!({"project": root, "changes": changes, "reconcile": reconcile})
}
