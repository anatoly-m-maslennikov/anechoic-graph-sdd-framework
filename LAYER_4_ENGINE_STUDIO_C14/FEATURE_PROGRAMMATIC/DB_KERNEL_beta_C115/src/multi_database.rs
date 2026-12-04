//! Owner-supplied, isolated query databases in one process.

use crate::database::Database;
use serde::Deserialize;
use std::{
    collections::HashSet,
    fs,
    os::unix::fs::{DirBuilderExt, FileTypeExt, MetadataExt},
    path::{Path, PathBuf},
};

type Error = Box<dyn std::error::Error + Send + Sync>;

pub(super) struct SocketGuard {
    path: PathBuf,
    identity: (u64, u64),
}

impl SocketGuard {
    pub(super) fn new(path: &Path) -> Result<Self, Error> {
        let metadata = fs::symlink_metadata(path)?;
        if !metadata.file_type().is_socket() || metadata.uid() != unsafe { crate::getuid() } {
            return Err("Owned socket identity is unavailable".into());
        }
        Ok(Self {
            path: path.to_owned(),
            identity: (metadata.dev(), metadata.ino()),
        })
    }
}

impl Drop for SocketGuard {
    fn drop(&mut self) {
        if let Ok(metadata) = fs::symlink_metadata(&self.path) {
            if metadata.file_type().is_socket() && (metadata.dev(), metadata.ino()) == self.identity
            {
                let _ = fs::remove_file(&self.path);
            }
        }
    }
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Config {
    extension_directory: String,
    databases: Vec<Entry>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Entry {
    instance_id: String,
    database: String,
    socket: String,
    grant_file: String,
    create: bool,
}

fn owner_directory(path: &Path, denied_mode: u32) -> Result<(), Error> {
    let metadata = fs::symlink_metadata(path)?;
    if !path.is_absolute()
        || !metadata.is_dir()
        || metadata.uid() != unsafe { crate::getuid() }
        || metadata.mode() & denied_mode != 0
        || path.canonicalize()? != path
    {
        return Err("Database owner directory is unavailable or unsafe".into());
    }
    Ok(())
}

fn private_directory(path: &Path) -> Result<(), Error> {
    owner_directory(path, 0o077)
}

fn database_directory(path: &Path) -> Result<(), Error> {
    owner_directory(path, 0o022)
}

fn private_file(path: &Path) -> Result<String, Error> {
    let metadata = fs::symlink_metadata(path)?;
    if !path.is_absolute()
        || !metadata.is_file()
        || metadata.uid() != unsafe { crate::getuid() }
        || metadata.mode() & 0o077 != 0
        || metadata.len() > 16384
    {
        return Err("Database owner configuration is unavailable or unsafe".into());
    }
    Ok(fs::read_to_string(path)?)
}

fn create_database(path: &Path, extension: &str) -> Result<(), Error> {
    let parent = path.parent().ok_or("Database requires a parent")?;
    database_directory(parent)?;
    // Create a valid DuckDB in an exclusive private directory. The final link is
    // atomic and fails if any file or symlink already occupies the requested path.
    let scratch = parent.join(format!(".c115-create-{}", uuid::Uuid::now_v7()));
    fs::DirBuilder::new().mode(0o700).create(&scratch)?;
    let temporary = scratch.join("database.duckdb");
    let result = (|| -> Result<(), Error> {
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
    result?;
    cleanup?;
    Ok(())
}

fn existing_database(path: &Path, extension: &str) -> Result<(u64, u64), Error> {
    let metadata = fs::symlink_metadata(path)?;
    if !metadata.is_file() || metadata.uid() != unsafe { crate::getuid() } {
        return Err("Existing database is unavailable or unsafe".into());
    }
    let identity = (metadata.dev(), metadata.ino());
    let database =
        Database::open_read_only(path.to_str().ok_or("Invalid database path")?, extension)?;
    let connection = database.connect()?;
    connection.exec("LOAD duckpgq")?;
    drop(connection);
    drop(database);
    let after = fs::symlink_metadata(path)?;
    if !after.is_file() || (after.dev(), after.ino()) != identity {
        return Err("Database identity changed during preflight".into());
    }
    Ok(identity)
}

fn path_available(path: &Path) -> Result<bool, Error> {
    match fs::symlink_metadata(path) {
        Ok(_) => Ok(false),
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => Ok(true),
        Err(error) => Err(error.into()),
    }
}

pub(super) fn run(args: &[String], phase: &mut &'static str) -> Result<(), Error> {
    *phase = "owner_config";
    if args.len() != 3 {
        return Err("usage: anechoic-db-kernel-beta --databases OWNER_CONFIG".into());
    }
    let config: Config = serde_json::from_str(&private_file(Path::new(&args[2]))?)?;
    if config.databases.len() < 2 || !Path::new(&config.extension_directory).is_absolute() {
        return Err("At least two explicitly selected databases are required".into());
    }
    let mut names = HashSet::new();
    let mut paths = HashSet::new();
    let mut tokens = HashSet::new();
    let mut identities = HashSet::new();
    *phase = "database_preflight";
    for entry in &config.databases {
        let database = Path::new(&entry.database);
        let socket = Path::new(&entry.socket);
        let parent = socket.parent().ok_or("Socket requires a parent")?;
        private_directory(parent)?;
        database_directory(database.parent().ok_or("Database requires a parent")?)?;
        if !database.is_absolute()
            || !socket.is_absolute()
            || database.file_name().is_none()
            || socket.file_name().is_none()
            || !names.insert(&entry.instance_id)
            || !paths.insert(&entry.database)
            || !paths.insert(&entry.socket)
        {
            return Err("Duplicate or unsafe database binding".into());
        }
        if !path_available(socket)? {
            return Err("Database socket is already occupied".into());
        }
        let grant = private_file(Path::new(&entry.grant_file))?;
        crate::admission::Admission::query_only(&grant, &entry.instance_id, socket)?;
        let value: serde_json::Value = serde_json::from_str(&grant)?;
        for item in value["grants"]
            .as_array()
            .ok_or("Invalid database grants")?
        {
            let token = item["token"].as_str().ok_or("Invalid database token")?;
            if !tokens.insert(token.to_owned()) {
                return Err("Database credentials must be distinct".into());
            }
        }
        if entry.create {
            if !path_available(database)? {
                return Err("Database already exists".into());
            }
        } else if !identities.insert(existing_database(database, &config.extension_directory)?) {
            return Err("Database files must have distinct identities".into());
        }
    }
    *phase = "database_create";
    for entry in &config.databases {
        if entry.create {
            create_database(Path::new(&entry.database), &config.extension_directory)?;
        }
    }
    // Created databases remain at the requested paths if a later startup step
    // fails. Never delete an admitted database as a rollback of server startup.
    *phase = "database_revalidate";
    identities.clear();
    let mut bound = Vec::with_capacity(config.databases.len());
    for entry in config.databases {
        let identity = existing_database(Path::new(&entry.database), &config.extension_directory)?;
        if !identities.insert(identity) {
            return Err("Database files must have distinct identities".into());
        }
        bound.push((entry, identity));
    }
    *phase = "database_start";
    let mut threads = Vec::new();
    let mut starts = Vec::new();
    for (entry, identity) in bound {
        let argv = vec![
            args[0].clone(),
            entry.database,
            entry.socket,
            entry.instance_id,
            entry.grant_file,
            config.extension_directory.clone(),
            "--query-generation".into(),
        ];
        let (sender, receiver) = std::sync::mpsc::channel();
        let (start, wait) = std::sync::mpsc::channel();
        starts.push(start);
        threads.push(std::thread::spawn(move || {
            let mut phase = "admission";
            crate::run_args(argv, &mut phase, Some(sender), Some(identity), Some(wait))
        }));
        if receiver.recv().is_err() {
            drop(starts);
            for thread in threads {
                let _ = thread.join();
            }
            return Err("Database listener failed during startup".into());
        }
    }
    for start in starts {
        start.send(())?;
    }
    *phase = "serve";
    for thread in threads {
        thread.join().map_err(|_| "Database listener failed")??;
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn creation_is_exclusive_and_existing_bytes_survive() {
        let root = tempfile::tempdir().unwrap();
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(root.path(), fs::Permissions::from_mode(0o700)).unwrap();
        let target = root.path().canonicalize().unwrap().join("database.duckdb");
        create_database(&target, "").unwrap();
        let before = fs::read(&target).unwrap();
        assert!(create_database(&target, "").is_err());
        assert_eq!(fs::read(&target).unwrap(), before);
        assert_eq!(fs::read_dir(root.path()).unwrap().count(), 1);
        let database = Database::open_read_only(target.to_str().unwrap(), "").unwrap();
        assert!(
            database
                .connect()
                .unwrap()
                .exec("CREATE TABLE denied (i INTEGER)")
                .is_err()
        );
    }

    #[test]
    fn socket_guard_removes_only_its_own_socket() {
        let root = tempfile::tempdir().unwrap();
        let path = root.path().join("service.sock");
        let listener = std::os::unix::net::UnixListener::bind(&path).unwrap();
        let guard = SocketGuard::new(&path).unwrap();
        drop(guard);
        assert!(!path.exists());
        drop(listener);
        let listener = std::os::unix::net::UnixListener::bind(&path).unwrap();
        let guard = SocketGuard::new(&path).unwrap();
        fs::remove_file(&path).unwrap();
        fs::write(&path, b"replacement").unwrap();
        drop(guard);
        assert_eq!(fs::read(&path).unwrap(), b"replacement");
        drop(listener);
    }
}
