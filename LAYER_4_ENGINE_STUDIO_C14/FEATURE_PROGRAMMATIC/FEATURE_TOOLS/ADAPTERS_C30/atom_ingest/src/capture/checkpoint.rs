use std::{collections::HashMap, path::Path};

use duckdb::Connection;

use crate::{Result, staging};

use super::ARCHIVE_DIR;

#[derive(Default)]
pub(super) struct Checkpoint {
    pub(super) pending: HashMap<String, Option<String>>,
    pub(super) reused: u64,
    pub(super) removed: u64,
}

impl Checkpoint {
    pub(super) fn load(connection: &Connection) -> Result<Self> {
        Ok(Self {
            pending: staging::checkpoint(connection)?,
            ..Self::default()
        })
    }

    pub(super) fn report(&self, operation: &str, count: u64) {
        eprintln!(
            "{operation}: reused {}, restaged {}, removed {}",
            self.reused,
            count - self.reused,
            self.removed
        );
    }

    pub(super) fn remove_missing(
        &mut self,
        connection: &Connection,
        archived: bool,
    ) -> Result<()> {
        for (path, _) in self.pending.extract_if(|path, _| {
            let in_archive = Path::new(path).parent().is_some_and(|parent| {
                parent.iter().any(|part| part == ARCHIVE_DIR)
            });
            in_archive == archived
        }) {
            staging::remove(connection, &path)?;
            self.removed += 1;
        }
        Ok(())
    }
}
