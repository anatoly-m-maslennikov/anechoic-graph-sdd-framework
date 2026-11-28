use std::{io, path::PathBuf};

use duckdb::Connection;
use walkdir::{DirEntry, WalkDir};

use crate::{Result, staging};

use super::{
    ARCHIVE_DIR, Capture, checkpoint::Checkpoint,
    scan_directory::ScanDirectory,
};

impl Capture {
    pub(crate) fn startup(&self, connection: &mut Connection) -> Result<u64> {
        self.capture_phases(connection, &mut Checkpoint::default())
    }

    pub(crate) fn resume(&self, connection: &mut Connection) -> Result<u64> {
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
        let control = self.control_identity()?;
        let tx = connection.transaction()?;
        let mut scan = ScanDirectory::new(&self.descriptor);
        let (count, archives) =
            self.non_archived(&tx, checkpoint, &mut scan)?;
        checkpoint.remove_missing(&tx, false)?;
        scan.verify()?;
        self.verify_control(control)?;
        tx.commit()?;
        if !self.load_archives
            || (archives.is_empty() && checkpoint.pending.is_empty())
        {
            return Ok(count);
        }
        let tx = connection.transaction()?;
        let mut scan = ScanDirectory::new(&self.descriptor);
        let archived = self.archived(&tx, archives, checkpoint, &mut scan)?;
        checkpoint.remove_missing(&tx, true)?;
        scan.verify()?;
        self.verify_control(control)?;
        tx.commit()?;
        Ok(count + archived)
    }

    pub(crate) fn reconcile(
        &self,
        connection: &mut Connection,
    ) -> Result<u64> {
        self.verify_root()?;
        let control = self.control_identity()?;
        let tx = connection.transaction()?;
        let mut checkpoint = Checkpoint::load(&tx)?;
        let mut scan = ScanDirectory::new(&self.descriptor);
        let (count, archives) =
            self.non_archived(&tx, &mut checkpoint, &mut scan)?;
        checkpoint.remove_missing(&tx, false)?;
        let archived =
            self.archived(&tx, archives, &mut checkpoint, &mut scan)?;
        checkpoint.remove_missing(&tx, true)?;
        scan.verify()?;
        self.verify_control(control)?;
        tx.commit()?;
        if count + archived != checkpoint.reused || checkpoint.removed != 0 {
            checkpoint.report("watch reconcile", count + archived);
        }
        Ok(count + archived)
    }

    pub(crate) fn withdraw(
        &self,
        connection: &mut Connection,
    ) -> Result<usize> {
        self.verify_root()?;
        let tx = connection.transaction()?;
        let count = staging::clear(&tx)?;
        self.verify_root()?;
        match self.control_identity() {
            Err(error) if error.kind() == io::ErrorKind::NotFound => {}
            Err(error) => return Err(error.into()),
            Ok(_) => {
                return Err(io::Error::from(io::ErrorKind::WouldBlock).into());
            }
        }
        tx.commit()?;
        Ok(count)
    }

    fn non_archived(
        &self,
        connection: &Connection,
        checkpoint: &mut Checkpoint,
        scan: &mut ScanDirectory<'_>,
    ) -> Result<(u64, Vec<PathBuf>)> {
        let mut batch = staging::Batch::new(connection)?;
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
                    scan,
                    checkpoint,
                    entry.path(),
                )?);
            }
        }
        batch.flush()?;
        Ok((count, archives))
    }

    fn archived(
        &self,
        connection: &Connection,
        archives: Vec<PathBuf>,
        checkpoint: &mut Checkpoint,
        scan: &mut ScanDirectory<'_>,
    ) -> Result<u64> {
        if archives.is_empty() {
            return Ok(0);
        }
        let mut batch = staging::Batch::new(connection)?;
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
                        scan,
                        checkpoint,
                        entry.path(),
                    )?);
                }
            }
        }
        batch.flush()?;
        Ok(count)
    }
}
