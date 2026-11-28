use std::{
    collections::HashMap,
    ffi::OsStr,
    fs::File,
    io::{self, Read},
    os::unix::fs::MetadataExt,
    path::{Component, Path, PathBuf},
};

use duckdb::Connection;
use rustix::fs::{
    AtFlags, FileType, Mode, OFlags, Stat, fstat, open, openat, statat,
};
use sha2::{Digest, Sha256};
use walkdir::{DirEntry, WalkDir};

use crate::{Result, carrier, manifest, staging};

const MAX_FILE_BYTES: usize = 64 * 1024 * 1024;
const ARCHIVE_DIR: &str = "09_archived";
const SOURCE_VERSION_BYTES: usize = 160;

pub struct Capture {
    pub root: PathBuf,
    pub control: PathBuf,
    pub binding: String,
    file_prefix: String,
    descriptor: File,
    load_archives: bool,
}

impl Capture {
    pub fn new(
        root: &Path,
        manifest_file: &Path,
        load_archives: bool,
    ) -> Result<Self> {
        let root = root.canonicalize()?;
        if !one_part(manifest_file)
            || manifest_file.extension() != Some(OsStr::new("md"))
            || protected(&root.join(manifest_file))
        {
            return Err(
                "Manifest must name a Markdown file at Project root".into()
            );
        }
        let descriptor = File::from(open(
            &root,
            OFlags::RDONLY | OFlags::DIRECTORY | OFlags::NOFOLLOW,
            Mode::empty(),
        )?);
        let manifest_path = root.join(manifest_file);
        let (raw, _) = read_from(&descriptor, manifest_file, MAX_FILE_BYTES)
            .map_err(|error| {
            format!(
                "cannot read Manifest {}: {error}",
                manifest_path.display()
            )
        })?;
        let project = manifest::parse(&raw).map_err(|error| {
            format!("invalid Manifest {}: {error}", manifest_path.display())
        })?;
        let control = project.control(&root)?;
        let mut binding = Sha256::new();
        binding.update(b"anechoic-atom-ingest-resume-v3\0");
        binding.update(root.as_os_str().as_encoded_bytes());
        binding.update([0]);
        binding.update(manifest_file.as_os_str().as_encoded_bytes());
        binding.update([0]);
        binding.update(control.as_os_str().as_encoded_bytes());
        binding.update([0, u8::from(load_archives)]);
        binding.update(staging::BATCH_BYTES.to_string());
        binding.update(Sha256::digest(raw));
        Ok(Self {
            root,
            control,
            binding: format!("{:x}", binding.finalize()),
            file_prefix: format!("{}-", project.prefix),
            descriptor,
            load_archives,
        })
    }

    fn included(&self, path: &Path) -> bool {
        path.extension() == Some(OsStr::new("md"))
            && path
                .file_stem()
                .and_then(OsStr::to_str)
                .is_some_and(|name| {
                    name.strip_prefix(&self.file_prefix).is_some_and(|tail| {
                        matches!(
                            tail.as_bytes(),
                            [b'T' | b'S' | b'P', b'-', ..]
                        )
                    })
                })
            && self.control_path(path)
    }

    pub fn control_path(&self, path: &Path) -> bool {
        path.strip_prefix(&self.control).is_ok_and(|relative| {
            !protected(path)
                && !relative.starts_with("000_ANECHOIC_framework")
                && (self.load_archives
                    || !relative.iter().any(|part| part == ARCHIVE_DIR))
        })
    }

    pub fn verify_root(&self) -> Result<()> {
        let held = self.descriptor.metadata()?;
        if !self.root.symlink_metadata().is_ok_and(|current| {
            current.is_dir()
                && (current.dev(), current.ino()) == (held.dev(), held.ino())
        }) {
            return Err(
                "Project root changed during capture; restart the loader"
                    .into(),
            );
        }
        Ok(())
    }

    pub fn startup(&self, connection: &mut Connection) -> Result<u64> {
        self.capture_phases(connection, &mut Checkpoint::default())
    }

    pub fn resume(&self, connection: &mut Connection) -> Result<u64> {
        staging::validate_binding(connection, &self.binding)?;
        let mut checkpoint = Checkpoint::load(connection)?;
        let count = self.capture_phases(connection, &mut checkpoint)?;
        checkpoint.report("resume", count);
        Ok(count)
    }

    fn capture_phases(
        &self,
        connection: &mut Connection,
        checkpoint: &mut Checkpoint,
    ) -> Result<u64> {
        self.verify_root()?;
        let tx = connection.transaction()?;
        let (count, archives) = self.non_archived(&tx, checkpoint)?;
        checkpoint.remove_missing(&tx, false)?;
        self.verify_root()?;
        tx.commit()?;
        if !self.load_archives
            || (archives.is_empty() && checkpoint.pending.is_empty())
        {
            return Ok(count);
        }
        let tx = connection.transaction()?;
        let archived = self.archived(&tx, archives, checkpoint)?;
        checkpoint.remove_missing(&tx, true)?;
        self.verify_root()?;
        tx.commit()?;
        Ok(count + archived)
    }

    pub fn reconcile(&self, connection: &mut Connection) -> Result<u64> {
        self.verify_root()?;
        let tx = connection.transaction()?;
        let mut checkpoint = Checkpoint::load(&tx)?;
        let (count, archives) = self.non_archived(&tx, &mut checkpoint)?;
        checkpoint.remove_missing(&tx, false)?;
        let archived = self.archived(&tx, archives, &mut checkpoint)?;
        checkpoint.remove_missing(&tx, true)?;
        self.verify_root()?;
        tx.commit()?;
        if count + archived != checkpoint.reused || checkpoint.removed != 0 {
            checkpoint.report("watch reconcile", count + archived);
        }
        Ok(count + archived)
    }

    fn non_archived(
        &self,
        connection: &Connection,
        checkpoint: &mut Checkpoint,
    ) -> Result<(u64, Vec<PathBuf>)> {
        let mut batch = staging::Batch::new(connection)?;
        let mut scan = ScanDirectory::new(&self.descriptor);
        let mut count = 0;
        let mut archives = Vec::new();
        for entry in WalkDir::new(&self.control)
            .follow_root_links(false)
            .max_open(16)
            .into_iter()
            .filter_entry(|entry: &DirEntry| {
                if !self.control_path(entry.path()) {
                    return false;
                }
                if entry.depth() > 0
                    && entry.file_type().is_dir()
                    && entry.file_name() == ARCHIVE_DIR
                {
                    archives.push(entry.path().to_owned());
                    return false;
                }
                true
            })
        {
            let entry = entry?;
            if entry.file_type().is_file() && self.included(entry.path()) {
                count += u64::from(self.stage_scan(
                    &mut batch,
                    &mut scan,
                    checkpoint,
                    entry.path(),
                )?);
            }
        }
        scan.verify()?;
        batch.flush()?;
        Ok((count, archives))
    }

    fn archived(
        &self,
        connection: &Connection,
        archives: Vec<PathBuf>,
        checkpoint: &mut Checkpoint,
    ) -> Result<u64> {
        if archives.is_empty() {
            return Ok(0);
        }
        let mut batch = staging::Batch::new(connection)?;
        let mut scan = ScanDirectory::new(&self.descriptor);
        let mut count = 0;
        for root in archives {
            for entry in WalkDir::new(root)
                .follow_links(false)
                .follow_root_links(false)
                .max_open(16)
                .into_iter()
                .filter_entry(|entry| self.control_path(entry.path()))
            {
                let entry = match entry {
                    Err(error)
                        if error.io_error().is_some_and(|error| {
                            error.kind() == io::ErrorKind::NotFound
                        }) =>
                    {
                        continue;
                    }
                    result => result?,
                };
                if entry.file_type().is_file() && self.included(entry.path()) {
                    count += u64::from(self.stage_scan(
                        &mut batch,
                        &mut scan,
                        checkpoint,
                        entry.path(),
                    )?);
                }
            }
        }
        scan.verify()?;
        batch.flush()?;
        Ok(count)
    }

    pub fn changed(
        &self,
        connection: &mut Connection,
        paths: &[PathBuf],
    ) -> Result<()> {
        if !paths.iter().any(|path| self.included(path)) {
            return Ok(());
        }
        self.verify_root()?;
        let tx = connection.transaction()?;
        for path in paths.iter().filter(|path| self.included(path)) {
            let path = self.relative(path)?;
            staging::remove(&tx, path)?;
        }
        {
            let mut batch = staging::Batch::new(&tx)?;
            for path in paths.iter().filter(|path| self.included(path)) {
                self.stage(&mut batch, self.relative(path)?, None)?;
            }
            batch.flush()?;
        }
        self.verify_root()?;
        tx.commit()?;
        Ok(())
    }

    pub fn relative<'a>(&self, path: &'a Path) -> Result<&'a str> {
        path.strip_prefix(&self.root)?
            .to_str()
            .ok_or_else(|| "carrier path is not UTF-8".into())
    }

    fn stage_scan(
        &self,
        batch: &mut staging::Batch<'_>,
        scan: &mut ScanDirectory<'_>,
        checkpoint: &mut Checkpoint,
        path: &Path,
    ) -> Result<bool> {
        let relative = self.relative(path)?;
        let parent = Path::new(relative).parent().ok_or("missing parent")?;
        let directory = scan.select(parent)?;
        if let Some(previous) = checkpoint.pending.remove(relative) {
            if let (Some(directory), Some(previous), Some(name)) =
                (directory, previous, path.file_name())
                && let Ok(info) =
                    statat(directory, name, AtFlags::SYMLINK_NOFOLLOW)
                && FileType::from_raw_mode(info.st_mode)
                    == FileType::RegularFile
                && version_text(file_version(&info)) == previous
            {
                checkpoint.reused += 1;
                return Ok(true);
            }
            batch.remove(relative)?;
            let staged = self.stage(batch, relative, directory)?;
            checkpoint.removed += u64::from(!staged);
            return Ok(staged);
        }
        self.stage(batch, relative, directory)
    }

    fn stage(
        &self,
        batch: &mut staging::Batch<'_>,
        relative: &str,
        directory: Option<&File>,
    ) -> Result<bool> {
        let overhead = relative.len()
            + staging::ROW_OVERHEAD_BYTES
            + SOURCE_VERSION_BYTES;
        let limit =
            MAX_FILE_BYTES.min(staging::BATCH_BYTES.saturating_sub(overhead));
        let path = Path::new(relative);
        let read = match directory {
            Some(directory) => read_file(directory, path, limit),
            None => read_from(&self.descriptor, path, limit),
        };
        let (raw, version) = match read {
            Ok(payload) => payload,
            Err(e) if e.kind() == io::ErrorKind::NotFound => return Ok(false),
            Err(e) => {
                let issue = match e.kind() {
                    io::ErrorKind::InvalidData => "CARRIER_FILE_LIMIT",
                    io::ErrorKind::WouldBlock => "CARRIER_CHANGED_DURING_READ",
                    _ => "CARRIER_READ_FAILED",
                };
                batch.append(
                    relative,
                    carrier::Carrier {
                        issue: Some(issue),
                        ..Default::default()
                    },
                    0,
                    None,
                )?;
                return Ok(true);
            }
        };
        batch.append(
            relative,
            carrier::parse(&raw),
            raw.len(),
            Some(&version),
        )?;
        Ok(true)
    }
}

#[derive(Default)]
struct Checkpoint {
    pending: HashMap<String, Option<String>>,
    reused: u64,
    removed: u64,
}

impl Checkpoint {
    fn load(connection: &Connection) -> Result<Self> {
        Ok(Self {
            pending: staging::checkpoint(connection)?,
            ..Self::default()
        })
    }

    fn report(&self, operation: &str, count: u64) {
        eprintln!(
            "{operation}: reused {}, restaged {}, removed {}",
            self.reused,
            count - self.reused,
            self.removed
        );
    }

    fn remove_missing(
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

fn protected(path: &Path) -> bool {
    path.iter().filter_map(OsStr::to_str).any(|name| {
        name == ".env"
            || name.starts_with(".env.")
            || name.ends_with(".env")
            || matches!(name, ".ssh" | ".aws" | ".gnupg")
    })
}

fn one_part(path: &Path) -> bool {
    let mut parts = path.components();
    matches!(parts.next(), Some(Component::Normal(_)))
        && parts.next().is_none()
}

struct ScanDirectory<'a> {
    root: &'a File,
    current: Option<(PathBuf, File)>,
}

impl<'a> ScanDirectory<'a> {
    fn new(root: &'a File) -> Self {
        Self {
            root,
            current: None,
        }
    }

    fn select(&mut self, parent: &Path) -> io::Result<Option<&File>> {
        if !self
            .current
            .as_ref()
            .is_some_and(|(path, _)| path == parent)
        {
            self.verify()?;
            // A failed open uses the per-file path to keep its diagnostic.
            self.current = open_directory(self.root, parent)
                .ok()
                .flatten()
                .map(|directory| (parent.to_owned(), directory));
        }
        Ok(self.current.as_ref().map(|(_, directory)| directory))
    }

    fn verify(&self) -> io::Result<()> {
        if let Some((path, directory)) = &self.current {
            let held = directory.metadata()?;
            // Keep rows from a moved directory out of the committed snapshot.
            let reopened = open_directory(self.root, path)
                .and_then(|parent| {
                    parent.ok_or(io::ErrorKind::NotFound.into())
                })
                .and_then(|parent| parent.metadata());
            if !reopened.is_ok_and(|parent| {
                (held.dev(), held.ino()) == (parent.dev(), parent.ino())
            }) {
                return Err(io::Error::new(
                    io::ErrorKind::WouldBlock,
                    format!(
                        "directory changed during scan: {}",
                        path.display()
                    ),
                ));
            }
        }
        Ok(())
    }
}

fn open_directory(root: &File, path: &Path) -> io::Result<Option<File>> {
    let mut directory = None;
    for part in path.components() {
        let Component::Normal(name) = part else {
            return Err(io::ErrorKind::InvalidInput.into());
        };
        let parent = directory.as_ref().unwrap_or(root);
        directory = Some(File::from(openat(
            parent,
            name,
            OFlags::RDONLY
                | OFlags::NOFOLLOW
                | OFlags::NONBLOCK
                | OFlags::DIRECTORY,
            Mode::empty(),
        )?));
    }
    Ok(directory)
}

fn read_from(
    root: &File,
    path: &Path,
    limit: usize,
) -> io::Result<(Vec<u8>, String)> {
    let parent = path.parent().ok_or(io::ErrorKind::InvalidInput)?;
    let directory = match open_directory(root, parent) {
        Err(error)
            if error.kind() == io::ErrorKind::NotADirectory
                || error.raw_os_error()
                    == Some(rustix::io::Errno::LOOP.raw_os_error()) =>
        {
            return Err(io::ErrorKind::NotFound.into());
        }
        result => result?,
    };
    let parent = directory.as_ref().unwrap_or(root);
    let name = path.file_name().ok_or(io::ErrorKind::InvalidInput)?;
    let info = statat(parent, name, AtFlags::SYMLINK_NOFOLLOW)?;
    if FileType::from_raw_mode(info.st_mode) != FileType::RegularFile {
        return Err(io::ErrorKind::NotFound.into());
    }
    read_file(parent, path, limit)
}

fn read_file(
    parent: &File,
    path: &Path,
    limit: usize,
) -> io::Result<(Vec<u8>, String)> {
    let name = path.file_name().ok_or(io::ErrorKind::InvalidInput)?;
    let flags = OFlags::RDONLY | OFlags::NOFOLLOW | OFlags::NONBLOCK;
    let mut file =
        File::from(match openat(parent, name, flags, Mode::empty()) {
            Err(rustix::io::Errno::LOOP) => {
                return Err(io::ErrorKind::NotFound.into());
            }
            result => result?,
        });
    let metadata = fstat(&file)?;
    if FileType::from_raw_mode(metadata.st_mode) != FileType::RegularFile {
        return Err(io::ErrorKind::NotFound.into());
    }
    let limit = limit as u64;
    let size = u64::try_from(metadata.st_size)
        .map_err(|_| io::ErrorKind::InvalidData)?;
    if size > limit {
        return Err(io::ErrorKind::InvalidData.into());
    }
    let mut raw = Vec::with_capacity(size as usize);
    file.by_ref().take(limit + 1).read_to_end(&mut raw)?;
    if raw.len() as u64 > limit {
        return Err(io::ErrorKind::InvalidData.into());
    }
    let version = file_version(&metadata);
    if version != file_version(&fstat(&file)?) {
        return Err(io::ErrorKind::WouldBlock.into());
    }
    Ok((raw, version_text(version)))
}

fn file_version(info: &Stat) -> [i128; 7] {
    [
        i128::from(info.st_dev),
        i128::from(info.st_ino),
        i128::from(info.st_size),
        i128::from(info.st_mtime),
        i128::from(info.st_mtime_nsec),
        i128::from(info.st_ctime),
        i128::from(info.st_ctime_nsec),
    ]
}

fn version_text(
    [device, inode, size, mtime, mtime_ns, ctime, ctime_ns]: [i128; 7],
) -> String {
    format!("{device}:{inode}:{size}:{mtime}:{mtime_ns}:{ctime}:{ctime_ns}")
}

#[cfg(test)]
mod tests {
    use std::{fs, time::SystemTime};

    use super::*;

    #[test]
    fn commits_foreground_before_archive_and_can_skip_archive() -> Result<()> {
        let stamp =
            SystemTime::now().duration_since(SystemTime::UNIX_EPOCH)?;
        let root = std::env::temp_dir().join(format!(
            "anechoic-ingest-{}-{}",
            std::process::id(),
            stamp.as_nanos(),
        ));
        fs::create_dir(&root)?;
        let root = root.canonicalize()?;
        let result = check_archive_startup(&root);
        fs::remove_dir_all(root)?;
        result
    }

    fn check_archive_startup(root: &Path) -> Result<()> {
        let control = Path::new("_anechoic_test");
        let manifest = Path::new("AN-S-1-SPEC-PROJECT_MANIFEST--test.md");
        let archive = root.join(control).join("tickets").join(ARCHIVE_DIR);
        fs::create_dir_all(&archive)?;
        fs::write(
            root.join(manifest),
            concat!(
                "---\natom_id: AN-S-1\ntier: -1\ncontainer: {component: C0}\n",
                "context: {template: project_manifest}\nstate: {status: active, version: 1}\n---\n",
                "\n## Formal Manifest\n\n```python anechoic-edsl\n",
                "ComponentManifest(name='Test', prefix='AN', ",
                "parameters={'root': {'prefix': 'underscore'}})\n```\n"
            ),
        )?;
        let valid = b"---\natom_id: AN-T-1\n---\nbody";
        fs::write(root.join("AN-S-1-outside.md"), valid)?;
        let dot = root.join(".anechoic_test");
        fs::create_dir(&dot)?;
        fs::write(dot.join("AN-T-3-wrong-directory.md"), valid)?;
        let foreground = root.join(control);
        fs::write(foreground.join("AN-T-1-active.md"), valid)?;
        fs::write(
            foreground.join("AN-P-1-plan.md"),
            b"---\natom_id: AN-P-1\n---\n",
        )?;
        fs::write(
            foreground.join("AN-S-1-spec.md"),
            b"---\natom_id: AN-S-1\n---\n",
        )?;
        fs::write(foreground.join("AN2-T-2-other.md"), valid)?;
        fs::write(foreground.join("AN-C-2-component.md"), valid)?;
        fs::write(foreground.join("README.md"), b"missing frontmatter")?;
        fs::write(archive.join("AN-T-1@1-old.md"), valid)?;
        fs::write(archive.join("AN-S-2-broken.md"), b"missing frontmatter")?;
        let capture = Capture::new(root, manifest, true)?;
        let mut db = Connection::open_in_memory()?;
        staging::initialize(&db, &capture.binding)?;
        db.execute_batch(
            "CREATE UNIQUE INDEX injected ON parsed_files (atom_id)",
        )?;
        assert!(capture.startup(&mut db).is_err());
        let parsed = |db: &Connection| {
            db.query_row("SELECT count(*) FROM parsed_files", [], |row| {
                row.get::<_, u64>(0)
            })
        };
        assert_eq!(parsed(&db)?, 3);
        assert!(capture.reconcile(&mut db).is_err());
        assert_eq!(parsed(&db)?, 3);

        let skip = Capture::new(root, manifest, false)?;
        let mut skip_db = Connection::open_in_memory()?;
        staging::initialize(&skip_db, &skip.binding)?;
        assert_eq!(skip.startup(&mut skip_db)?, 3);
        assert_eq!(parsed(&skip_db)?, 3);

        db.execute_batch("DROP INDEX injected")?;
        assert_eq!(capture.reconcile(&mut db)?, 5);
        assert_eq!(parsed(&db)?, 4);
        let issue: String =
            db.query_row("SELECT issue FROM failed_files", [], |row| {
                row.get(0)
            })?;
        assert_eq!(issue, "CARRIER_INVALID");

        assert_eq!(capture.resume(&mut db)?, 5);
        let active = foreground.join("AN-T-1-active.md");
        let before = active.metadata()?;
        fs::write(&active, b"---\natom_id: AN-T-1\n---\nedit")?;
        File::open(&active)?.set_times(
            fs::FileTimes::new().set_modified(before.modified()?),
        )?;
        fs::remove_file(foreground.join("AN-P-1-plan.md"))?;
        assert_eq!(capture.reconcile(&mut db)?, 4);
        assert_eq!(parsed(&db)?, 3);
        let edited: (String, String) = db.query_row(
            "SELECT body, source_sha256 FROM parsed_files
             WHERE source_path LIKE '%/AN-T-1-active.md'",
            [],
            |row| Ok((row.get(0)?, row.get(1)?)),
        )?;
        assert_eq!(edited.0, "edit");
        assert_eq!(
            edited.1,
            format!("{:x}", Sha256::digest(fs::read(&active)?)),
        );
        assert!(skip.resume(&mut db).is_err());

        fs::write(
            archive.join("AN-S-2-broken.md"),
            b"---\natom_id: AN-S-2\n---\nfixed",
        )?;
        assert_eq!(capture.resume(&mut db)?, 4);
        assert_eq!(parsed(&db)?, 4);

        let mut scan = ScanDirectory::new(&capture.descriptor);
        let relative = archive.strip_prefix(root)?;
        assert!(scan.select(relative)?.is_some());
        let moved = root.join("moved-archive");
        fs::rename(&archive, &moved)?;
        std::os::unix::fs::symlink(&moved, &archive)?;
        assert_eq!(
            scan.verify().map_err(|error| error.kind()),
            Err(io::ErrorKind::WouldBlock)
        );
        fs::remove_file(&archive)?;
        assert_eq!(capture.reconcile(&mut db)?, 2);
        assert_eq!(parsed(&db)?, 2);

        let link = foreground.join("AN-T-2-link.md");
        std::os::unix::fs::symlink(&active, &link)?;
        capture.changed(&mut db, &[link])?;
        assert!(staging::checkpoint(&db)?.values().all(Option::is_some));
        assert_eq!(capture.reconcile(&mut db)?, 2);

        let directory = foreground.join("plain.md");
        fs::create_dir(&directory)?;
        let carrier = directory.join("AN-T-2-moved.md");
        fs::write(&carrier, valid)?;
        capture.changed(&mut db, &[carrier])?;
        assert_eq!(parsed(&db)?, 3);
        let gone = root.join("gone");
        fs::rename(&directory, &gone)?;
        let renamed = notify::Event::new(notify::EventKind::Modify(
            notify::event::ModifyKind::Name(notify::event::RenameMode::From),
        ))
        .add_path(directory);
        assert!(crate::needs_reconciliation(&capture, &db, &renamed)?);
        let temporary = notify::Event::new(notify::EventKind::Remove(
            notify::event::RemoveKind::File,
        ))
        .add_path(foreground.join(".editor.tmp"));
        assert!(!crate::needs_reconciliation(&capture, &db, &temporary)?);
        use std::os::unix::ffi::OsStrExt;
        let non_utf8 = notify::Event::new(renamed.kind)
            .add_path(foreground.join(OsStr::from_bytes(b".editor.\xff")));
        assert!(!crate::needs_reconciliation(&capture, &db, &non_utf8)?);
        assert_eq!(capture.reconcile(&mut db)?, 2);

        let output_error = crate::output(root, root, true).err();
        assert_eq!(
            output_error.as_deref().map(ToString::to_string).as_deref(),
            Some("output directory must be outside the watched Project")
        );

        let manifest_path = root.join(manifest);
        let source = fs::read_to_string(&manifest_path)?;
        fs::write(
            &manifest_path,
            source.replace(
                "'root': {'prefix': 'underscore'}",
                concat!(
                    "'root': {'prefix': 'underscore'}, ",
                    "'paths': {'control_root': '.anechoic_other'}",
                ),
            ),
        )?;
        assert!(Capture::new(root, manifest, true).is_err());

        let original = root.with_extension("original");
        fs::rename(root, &original)?;
        fs::create_dir(root)?;
        let replaced = capture.reconcile(&mut db);
        fs::remove_dir(root)?;
        fs::rename(original, root)?;
        assert_eq!(parsed(&db)?, 2);
        assert_eq!(
            replaced
                .err()
                .as_deref()
                .map(ToString::to_string)
                .as_deref(),
            Some("Project root changed during capture; restart the loader")
        );
        Ok(())
    }
}
