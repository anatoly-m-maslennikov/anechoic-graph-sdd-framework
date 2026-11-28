use std::path::Path;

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
    ) && event.paths.iter().any(|path| path == control)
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
            && staging::has_descendants(connection, relative)?
        {
            return Ok(true);
        }
    }
    Ok(false)
}
