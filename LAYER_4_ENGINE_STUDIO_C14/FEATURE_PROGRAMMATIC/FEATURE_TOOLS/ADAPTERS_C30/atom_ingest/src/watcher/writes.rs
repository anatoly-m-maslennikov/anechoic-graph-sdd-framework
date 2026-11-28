use std::{collections::HashSet, os::unix::fs::MetadataExt, path::PathBuf};

use notify::{
    Event, EventKind,
    event::{ModifyKind, RenameMode},
};

use crate::capture::Capture;

const WRITE_PATH_LIMIT: usize = 1024;

#[derive(Default)]
pub(super) struct Writes {
    paths: HashSet<PathBuf>,
    orphaned: bool,
}

impl Writes {
    pub(super) fn clear(&mut self) {
        self.paths.clear();
        self.orphaned = false;
    }

    pub(super) fn observe(&mut self, capture: &Capture, event: &Event) {
        match event.kind {
            EventKind::Modify(ModifyKind::Data(_) | ModifyKind::Any) => {
                self.paths.extend(
                    event
                        .paths
                        .iter()
                        .filter(|path| capture.watched_path(path))
                        .cloned(),
                );
            }
            EventKind::Modify(ModifyKind::Name(RenameMode::Both)) => {
                if let [from, to] = event.paths.as_slice() {
                    self.orphaned |= self.paths.remove(to);
                    if self.paths.remove(from) {
                        if capture.watched_path(to) {
                            self.paths.insert(to.clone());
                        } else {
                            self.orphaned = true;
                        }
                    }
                }
            }
            EventKind::Remove(_)
            | EventKind::Modify(ModifyKind::Name(
                RenameMode::To | RenameMode::Any | RenameMode::Other,
            )) => {
                self.orphaned |=
                    event.paths.iter().any(|path| self.paths.contains(path));
            }
            _ => {}
        }
    }

    pub(super) fn requires_reconciliation(
        &self,
        capture: &Capture,
        paths: &[PathBuf],
    ) -> bool {
        self.orphaned
            || self.paths.len() > WRITE_PATH_LIMIT
            || paths.iter().any(|path| {
                capture.watched_path(path)
                    && match path.symlink_metadata() {
                        Ok(metadata) if metadata.is_file() => {
                            metadata.nlink() > 1
                        }
                        _ => self.paths.contains(path),
                    }
            })
    }
}
