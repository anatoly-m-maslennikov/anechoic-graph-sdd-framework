use notify::{
    Event, EventKind,
    event::{ModifyKind, RenameMode},
};
use serde_json::json;
use std::path::{Component, Path};
#[cfg(test)]
pub(super) fn scoped(
    root: &Path,
    control: &Path,
    path: &Path,
) -> Option<String> {
    scoped_extra(root, control, path, None)
}

pub(super) fn scoped_extra(
    root: &Path,
    control: &Path,
    path: &Path,
    extra: Option<&Path>,
) -> Option<String> {
    let relative = path.strip_prefix(root).ok()?;
    if relative.as_os_str().is_empty()
        || !relative
            .components()
            .all(|c| matches!(c, Component::Normal(_)))
    {
        return None;
    }
    if relative.iter().any(|part| {
        let name = part.to_string_lossy();
        name == ".env"
            || name.starts_with(".env.")
            || name.ends_with(".env")
            || matches!(name.as_ref(), ".ssh" | ".aws" | ".gnupg")
    }) {
        return None;
    }
    if path.starts_with(control) {
        if path
            .strip_prefix(control)
            .ok()?
            .starts_with("000_ANECHOIC_framework")
        {
            return None;
        }
    } else if extra != Some(path)
        && relative.iter().any(|part| {
            let name = part.to_string_lossy();
            let lower = name.to_ascii_lowercase();
            name.starts_with('.')
                || name.starts_with("_anechoic_")
                || matches!(
                    lower.as_str(),
                    "archive"
                        | "archives"
                        | "build"
                        | "coverage"
                        | "dist"
                        | "dist-packages"
                        | "env"
                        | "generated"
                        | "gen"
                        | "history"
                        | "node_modules"
                        | "out"
                        | "migration-evidence"
                        | "site-packages"
                        | "target"
                        | "temp"
                        | "tmp"
                        | "vendor"
                        | "venv"
                        | "__pycache__"
                )
        })
    {
        return None;
    }
    relative.to_str().map(str::to_owned)
}

#[cfg(test)]
pub(super) fn batch(
    root: &Path,
    control: &Path,
    events: impl IntoIterator<Item = Event>,
    lost: bool,
) -> serde_json::Value {
    batch_extra(root, control, None, events, lost)
}

pub(super) fn batch_extra(
    root: &Path,
    control: &Path,
    extra: Option<&Path>,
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
            .filter_map(|p| scoped_extra(root, control, p, extra))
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
