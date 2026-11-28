use std::{
    collections::HashSet,
    os::unix::fs::MetadataExt,
    path::{Path, PathBuf},
};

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
        if self.orphaned {
            return;
        }
        match event.kind {
            EventKind::Modify(ModifyKind::Data(_) | ModifyKind::Any) => {
                for path in event
                    .paths
                    .iter()
                    .filter(|path| capture.watched_path(path))
                {
                    self.remember(path);
                    if self.orphaned {
                        break;
                    }
                }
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

    fn remember(&mut self, path: &Path) {
        if !self.orphaned {
            if self.paths.len() < WRITE_PATH_LIMIT {
                self.paths.insert(path.to_owned());
            } else if !self.paths.contains(path) {
                self.orphaned = true;
            }
        }
    }

    pub(super) fn requires_reconciliation(
        &self,
        capture: &Capture,
        paths: &[PathBuf],
    ) -> bool {
        self.orphaned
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

#[cfg(test)]
mod tests {
    use super::{Path, WRITE_PATH_LIMIT, Writes};

    #[test]
    fn write_history_stays_bounded_during_reconciliation_retries() {
        let mut writes = Writes::default();
        for index in 0..WRITE_PATH_LIMIT {
            writes.remember(Path::new(&index.to_string()));
        }
        writes.remember(Path::new("0"));
        assert!(!writes.orphaned);
        for index in WRITE_PATH_LIMIT..WRITE_PATH_LIMIT * 20 {
            writes.remember(Path::new(&index.to_string()));
        }
        assert!(writes.orphaned);
        assert_eq!(writes.paths.len(), WRITE_PATH_LIMIT);
        writes.clear();
        writes.remember(Path::new("another"));
        assert_eq!(writes.paths.len(), 1);
        assert!(!writes.orphaned);
    }
}
