use std::{
    fs::File,
    io,
    path::{Path, PathBuf},
};

use duckdb::Connection;
use rustix::fs::{AtFlags, FileType, statat};

use crate::{Result, carrier, staging};

use super::{
    Capture, MAX_FILE_BYTES,
    checkpoint::Checkpoint,
    file_read::{
        ScanDirectory, file_version, read_file, read_from, version_text,
    },
};

const SOURCE_VERSION_BYTES: usize = 160;

impl Capture {
    pub(crate) fn changed(
        &self,
        connection: &mut Connection,
        paths: &[PathBuf],
    ) -> Result<()> {
        if !paths.iter().any(|path| self.included(path)) {
            return Ok(());
        }
        self.verify_root()?;
        let control = self.control_identity()?;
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
        self.verify_control(control)?;
        tx.commit()?;
        Ok(())
    }

    pub(super) fn stage_scan(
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
