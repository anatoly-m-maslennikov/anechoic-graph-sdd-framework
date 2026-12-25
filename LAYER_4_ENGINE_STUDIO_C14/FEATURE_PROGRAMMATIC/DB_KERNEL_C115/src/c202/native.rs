//! C202's internal file and connection owner. Transport admission is deliberately
//! separate: callers must authorize a selected path before invoking this module.
use crate::database::{self, Connection, Database};
use std::{
    collections::HashMap,
    fs,
    os::unix::fs::{DirBuilderExt, MetadataExt},
    path::{Path, PathBuf},
};

type Result<T> = database::Result<T>;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) struct FileIdentity {
    pub device: u64,
    pub inode: u64,
}

/// Native integration boundary: open the exact admitted primary file without
/// creation. Implementations must verify the identity of the actual opened
/// handle before DuckDB can use it, and keep sidecar IO within the admission.
/// The path-based, create-capable DuckDB C API does not implement this port.
pub(super) trait ExistingOnlyOpen {
    fn open_existing(
        &self,
        path: &Path,
        expected: FileIdentity,
        extension: &str,
    ) -> Result<Database>;
}

#[cfg(feature = "c202-native-open")]
mod duckdb_bridge;
#[cfg(feature = "c202-native-open")]
pub(super) use duckdb_bridge::DuckDbExistingOpen;

fn directory(path: &Path) -> Result<()> {
    let metadata = fs::symlink_metadata(path)?;
    if !path.is_absolute()
        || !metadata.is_dir()
        || metadata.uid() != unsafe { crate::getuid() }
        || metadata.mode() & 0o022 != 0
        || path.canonicalize()? != path
    {
        return Err("Database directory is unavailable or unsafe".into());
    }
    Ok(())
}

fn selected_path(path: &Path) -> Result<()> {
    if !path.is_absolute() || path.file_name().is_none() {
        return Err("Expected an absolute database file path".into());
    }
    directory(path.parent().ok_or("Database requires a parent")?)
}

fn identity(path: &Path) -> Result<FileIdentity> {
    let metadata = fs::symlink_metadata(path)?;
    if !metadata.is_file() || metadata.uid() != unsafe { crate::getuid() } {
        return Err("Existing database is unavailable or unsafe".into());
    }
    Ok(FileIdentity {
        device: metadata.dev(),
        inode: metadata.ino(),
    })
}

/// The final hard link is exclusive: neither an existing file nor a symlink
/// can be replaced. DuckDB never opens the requested destination for creation.
/// An unsuccessful cleanup after linking is a distinct *created* observation.
#[derive(Debug, PartialEq, Eq)]
pub(super) enum CreateOutcome {
    Created,
    CreatedCleanupFailed,
}

pub(super) fn create_exclusive(path: &Path, extension: &str) -> Result<CreateOutcome> {
    selected_path(path)?;
    let parent = path.parent().ok_or("Database requires a parent")?;
    let scratch = parent.join(format!(".c202-create-{}", uuid::Uuid::now_v7()));
    fs::DirBuilder::new().mode(0o700).create(&scratch)?;
    let temporary = scratch.join("database.duckdb");
    let created = (|| -> Result<()> {
        let database = Database::open(
            temporary.to_str().ok_or("Invalid database path")?,
            extension,
        )?;
        let connection = database.connect()?;
        connection.exec("CHECKPOINT")?;
        drop(connection);
        drop(database);
        fs::hard_link(&temporary, path)?;
        Ok(())
    })();
    let cleanup = fs::remove_dir_all(&scratch);
    created?;
    Ok(if cleanup.is_ok() {
        CreateOutcome::Created
    } else {
        CreateOutcome::CreatedCleanupFailed
    })
}

/// RO and RW are distinct logical connections to the *same* DuckDB handle.
/// RO enforcement belongs to the read-only transaction in the execute slice,
/// not to a second independently opened READ_ONLY DuckDB database.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(super) enum Mode {
    Ro,
    Rw,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) struct Handle {
    pub path: PathBuf,
    pub mode: Mode,
    pub id: String,
}

struct Entry {
    // Drop connections before their database.
    ro: Option<Connection>,
    rw: Option<Connection>,
    ro_id: Option<String>,
    rw_id: Option<String>,
    database: Database,
    identity: FileIdentity,
    extension: String,
}

#[derive(Default)]
pub(super) struct Registry {
    entries: HashMap<PathBuf, Entry>,
}

impl Registry {
    /// Only an already-existing, regular, owner-held canonical file is admitted.
    /// The path argument is a selected internal path, not a wire-level grant.
    pub fn open_existing(
        &mut self,
        native: &impl ExistingOnlyOpen,
        path: &Path,
        extension: &str,
        mode: Mode,
    ) -> Result<Handle> {
        selected_path(path)?;
        let before = identity(path)?;
        if path.canonicalize()? != path {
            return Err("Expected a canonical database path".into());
        }
        if !self.entries.contains_key(path) {
            if self.entries.values().any(|entry| entry.identity == before) {
                return Err("Database identity already admitted under another path".into());
            }
            // Revalidation protects handle publication; the native boundary,
            // not this check, must enforce no creation and pin the opened file.
            let database = native.open_existing(path, before, extension)?;
            if identity(path)? != before {
                return Err("Database identity changed during open".into());
            }
            self.entries.insert(path.to_owned(), Entry {
                ro: None,
                rw: None,
                ro_id: None,
                rw_id: None,
                database,
                identity: before,
                extension: extension.to_owned(),
            });
        }
        let entry = self.entries.get_mut(path).ok_or("Database registry unavailable")?;
        if entry.extension != extension {
            return Err("Database configuration changed after admission".into());
        }
        if identity(path)? != entry.identity {
            return Err("Database identity changed after admission".into());
        }
        let (connection, id) = match mode {
            Mode::Ro => (&mut entry.ro, &mut entry.ro_id),
            Mode::Rw => (&mut entry.rw, &mut entry.rw_id),
        };
        if connection.is_none() {
            *connection = Some(entry.database.connect()?);
            *id = Some(uuid::Uuid::new_v4().to_string());
        }
        Ok(Handle {
            path: path.to_owned(),
            mode,
            id: id.clone().ok_or("Database connection unavailable")?,
        })
    }

    /// Reject a forged, stale, or cross-mode handle before native execution.
    pub fn connection(&self, handle: &Handle) -> Option<&Connection> {
        let entry = self.entries.get(&handle.path)?;
        if identity(&handle.path).ok()? != entry.identity {
            return None;
        }
        match handle.mode {
            Mode::Ro if entry.ro_id.as_deref() == Some(&handle.id) => entry.ro.as_ref(),
            Mode::Rw if entry.rw_id.as_deref() == Some(&handle.id) => entry.rw.as_ref(),
            _ => None,
        }
    }
}
