use std::{ffi::OsStr, os::unix::fs::MetadataExt, path::Path};

use duckdb::Connection;
use notify::{
    Event, EventKind,
    event::{CreateKind, ModifyKind, RemoveKind},
};

use crate::{Result, capture::Capture, staging};

pub(super) fn control_moved(control: &Path, event: &Event) -> bool {
    matches!(
        event.kind,
        EventKind::Create(_)
            | EventKind::Remove(_)
            | EventKind::Modify(ModifyKind::Name(_))
    ) && event
        .paths
        .iter()
        .any(|path| path == control || macos_control_alias(control, path))
}

fn macos_control_alias(control: &Path, path: &Path) -> bool {
    cfg!(target_os = "macos")
        && path.parent() == control.parent()
        && control
            .file_name()
            .and_then(OsStr::to_str)
            .zip(path.file_name().and_then(OsStr::to_str))
            .is_some_and(|(expected, actual)| {
                caseless::canonical_caseless_match_str(expected, actual)
            })
}

pub(crate) fn needs_reconciliation(
    capture: &Capture,
    connection: &Connection,
    event: &Event,
) -> Result<bool> {
    if !matches!(
        event.kind,
        EventKind::Create(_)
            | EventKind::Remove(_)
            | EventKind::Modify(ModifyKind::Name(_))
            | EventKind::Any
    ) {
        return Ok(false);
    }
    let file_event = matches!(
        event.kind,
        EventKind::Create(CreateKind::File)
            | EventKind::Remove(RemoveKind::File)
    );
    let folder_event = matches!(
        event.kind,
        EventKind::Create(CreateKind::Folder)
            | EventKind::Remove(RemoveKind::Folder)
    );
    if event.paths.contains(&capture.root) {
        return Ok(true);
    }
    for path in event.paths.iter().filter(|path| capture.control_path(path)) {
        if path == &capture.control {
            return Ok(true);
        }
        if file_event {
            continue;
        }
        if folder_event
            || path.symlink_metadata().is_ok_and(|data| data.is_dir())
        {
            return Ok(true);
        }
        if let Ok(relative) = capture.relative(path)
            && (staging::has_descendants(connection, relative)?
                || cfg!(target_os = "macos")
                    && matches!(
                        event.kind,
                        EventKind::Modify(ModifyKind::Name(_))
                    )
                    && aliased_spelling(capture, connection, path, relative)?)
        {
            return Ok(true);
        }
    }
    Ok(false)
}

fn aliased_spelling(
    capture: &Capture,
    connection: &Connection,
    path: &Path,
    relative: &str,
) -> Result<bool> {
    let Ok(info) = path.symlink_metadata() else {
        return Ok(false);
    };
    if !info.is_file() {
        return Ok(false);
    }
    let Ok(canonical) = path.canonicalize() else {
        return Ok(false);
    };
    if canonical != path {
        return Ok(true);
    }
    let inode = format!("{}:{}:", info.dev(), info.ino());
    Ok(staging::source_aliases(connection, relative, &inode)?
        .iter()
        .any(|old| {
            capture
                .root
                .join(old)
                .canonicalize()
                .is_ok_and(|old| old == canonical)
        }))
}
