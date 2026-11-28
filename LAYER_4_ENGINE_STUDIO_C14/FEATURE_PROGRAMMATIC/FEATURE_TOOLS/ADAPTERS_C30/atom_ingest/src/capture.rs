use std::{
    ffi::OsStr,
    fs::{self, File},
    io::{self, Read},
    os::unix::fs::MetadataExt,
    path::{Component, Path, PathBuf},
};

use duckdb::{Connection, params};
use rustix::fs::{Mode, OFlags, open, openat};
use walkdir::{DirEntry, WalkDir};

use crate::{Result, carrier, staging};

const MAX_FILE_BYTES: usize = 64 * 1024 * 1024;

pub struct Capture {
    pub root: PathBuf,
    pub control: PathBuf,
    manifest: PathBuf,
    descriptor: File,
}

impl Capture {
    pub fn new(root: &Path, control: &Path, manifest: &Path) -> Result<Self> {
        let root = root.canonicalize()?;
        if !one_part(control) || !one_part(manifest) {
            return Err(
                "control and manifest must name direct Project entries".into(),
            );
        }
        let descriptor = File::from(open(
            &root,
            OFlags::RDONLY | OFlags::DIRECTORY | OFlags::NOFOLLOW,
            Mode::empty(),
        )?);
        let control = root.join(control);
        let manifest = root.join(manifest);
        if !control.symlink_metadata()?.file_type().is_dir()
            || !manifest.symlink_metadata()?.file_type().is_file()
        {
            return Err("control directory or manifest is invalid".into());
        }
        Ok(Self {
            root,
            control,
            manifest,
            descriptor,
        })
    }

    fn included(&self, path: &Path) -> bool {
        !protected(path)
            && path.starts_with(&self.root)
            && path.extension() == Some(OsStr::new("md"))
            && (path == self.manifest
                || self.control_path(path)
                || path.parent() == Some(self.root.as_path())
                    && path.file_name().and_then(OsStr::to_str).is_some_and(
                        |name| name.contains("-SPEC-PROJECT_GOAL--"),
                    ))
    }

    pub fn control_path(&self, path: &Path) -> bool {
        !protected(path)
            && path.starts_with(&self.control)
            && !path.starts_with(self.control.join("000_ANECHOIC_framework"))
    }

    pub fn full(&self, connection: &mut Connection) -> Result<u64> {
        let tx = connection.transaction()?;
        tx.execute_batch(
            "DELETE FROM parsed_files; DELETE FROM failed_files",
        )?;
        let count = {
            let mut batch = staging::Batch::new(&tx)?;
            let mut count = 0;
            for item in fs::read_dir(&self.root)? {
                let item = item?;
                if item.file_type()?.is_file() && self.included(&item.path()) {
                    count += u64::from(self.stage(&mut batch, &item.path())?);
                }
            }
            for entry in WalkDir::new(&self.control)
                .follow_links(false)
                .max_open(16)
                .into_iter()
                .filter_entry(|entry: &DirEntry| {
                    self.control_path(entry.path())
                })
            {
                let entry = entry?;
                if entry.file_type().is_file() && self.included(entry.path()) {
                    count += u64::from(self.stage(&mut batch, entry.path())?);
                }
            }
            batch.flush()?;
            count
        };
        tx.commit()?;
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
        let tx = connection.transaction()?;
        for path in paths.iter().filter(|path| self.included(path)) {
            let path = self.relative(path)?;
            tx.execute(
                "DELETE FROM parsed_files WHERE source_path = ?",
                params![path],
            )?;
            tx.execute(
                "DELETE FROM failed_files WHERE source_path = ?",
                params![path],
            )?;
        }
        {
            let mut batch = staging::Batch::new(&tx)?;
            for path in paths.iter().filter(|path| self.included(path)) {
                self.stage(&mut batch, path)?;
            }
            batch.flush()?;
        }
        tx.commit()?;
        Ok(())
    }

    fn relative<'a>(&self, path: &'a Path) -> Result<&'a str> {
        path.strip_prefix(&self.root)?
            .to_str()
            .ok_or_else(|| "carrier path is not UTF-8".into())
    }

    fn stage(
        &self,
        batch: &mut staging::Batch<'_>,
        path: &Path,
    ) -> Result<bool> {
        let relative = self.relative(path)?;
        let limit = MAX_FILE_BYTES
            .min(staging::BATCH_BYTES.saturating_sub(relative.len() + 128));
        let raw = match read_from(&self.descriptor, Path::new(relative), limit)
        {
            Ok(raw) => raw,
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
                )?;
                return Ok(true);
            }
        };
        batch.append(relative, carrier::parse(&raw), raw.len())?;
        Ok(true)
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

fn read_from(root: &File, path: &Path, limit: usize) -> io::Result<Vec<u8>> {
    let mut directory = None;
    let mut parts = path.components().peekable();
    while let Some(part) = parts.next() {
        let Component::Normal(name) = part else {
            return Err(io::ErrorKind::InvalidInput.into());
        };
        let parent = directory.as_ref().unwrap_or(root);
        let flags = OFlags::RDONLY | OFlags::NOFOLLOW | OFlags::NONBLOCK;
        if parts.peek().is_some() {
            directory = Some(File::from(openat(
                parent,
                name,
                flags | OFlags::DIRECTORY,
                Mode::empty(),
            )?));
            continue;
        }
        let mut file = File::from(openat(parent, name, flags, Mode::empty())?);
        let metadata = file.metadata()?;
        if !metadata.is_file() {
            return Err(io::ErrorKind::PermissionDenied.into());
        }
        let limit = limit as u64;
        if metadata.len() > limit {
            return Err(io::ErrorKind::InvalidData.into());
        }
        let mut raw = Vec::with_capacity(metadata.len() as usize);
        file.by_ref().take(limit + 1).read_to_end(&mut raw)?;
        if raw.len() as u64 > limit {
            return Err(io::ErrorKind::InvalidData.into());
        }
        if file_version(&metadata) != file_version(&file.metadata()?) {
            return Err(io::ErrorKind::WouldBlock.into());
        }
        return Ok(raw);
    }
    Err(io::ErrorKind::InvalidInput.into())
}

fn file_version(info: &fs::Metadata) -> (u64, i64, i64, i64, i64) {
    (
        info.len(),
        info.mtime(),
        info.mtime_nsec(),
        info.ctime(),
        info.ctime_nsec(),
    )
}
