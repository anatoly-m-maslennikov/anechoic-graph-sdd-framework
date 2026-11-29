use duckdb::{Appender, Connection, params};

use crate::carrier::Carrier;

use super::{BATCH_BYTES, BATCH_ROWS, remove};

pub(crate) const ROW_OVERHEAD_BYTES: usize = 128;

pub(crate) struct Batch<'a> {
    connection: &'a Connection,
    parsed: Appender<'a>,
    failed: Appender<'a>,
    rows: usize,
    bytes: usize,
}

impl<'a> Batch<'a> {
    pub(crate) fn new(connection: &'a Connection) -> duckdb::Result<Self> {
        Ok(Self {
            connection,
            parsed: connection.appender("parsed_files")?,
            failed: connection.appender("failed_files")?,
            rows: 0,
            bytes: 0,
        })
    }

    pub(crate) fn remove(&self, path: &str) -> duckdb::Result<()> {
        remove(self.connection, path)
    }

    pub(crate) fn append(
        &mut self,
        path: &str,
        row: Carrier<'_>,
        input_bytes: usize,
        source_version: Option<&str>,
    ) -> crate::Result<()> {
        let bytes = path
            .len()
            .saturating_add(input_bytes)
            .saturating_add(source_version.map_or(0, str::len))
            .saturating_add(ROW_OVERHEAD_BYTES);
        // Keep a metadata-only diagnostic even when it needs its own batch.
        let bytes = if row.issue.is_some() && input_bytes == 0 {
            bytes.min(BATCH_BYTES)
        } else {
            bytes
        };
        if bytes > BATCH_BYTES {
            return Err(
                format!("staging row exceeds byte limit: {path}").into()
            );
        }
        if self.rows >= BATCH_ROWS || bytes > BATCH_BYTES - self.bytes {
            self.flush()?;
        }
        if let Some(issue) = row.issue {
            self.failed.append_row(params![
                path,
                row.sha256,
                issue,
                source_version
            ])?;
        } else {
            self.parsed.append_row(params![
                path,
                row.sha256,
                row.atom_id,
                row.status,
                row.version,
                row.header,
                row.body,
                source_version,
            ])?;
        }
        self.rows += 1;
        self.bytes += bytes;
        Ok(())
    }

    pub(crate) fn flush(&mut self) -> duckdb::Result<()> {
        self.parsed.flush()?;
        self.failed.flush()?;
        self.rows = 0;
        self.bytes = 0;
        Ok(())
    }
}
