use duckdb::{Appender, Connection, params};

use super::facts::Facts;

const BATCH_ROWS: usize = 2048;

pub(super) struct Batch<'a> {
    sources: Appender<'a>,
    sites: Appender<'a>,
    forwarded: Appender<'a>,
    rows: usize,
}

impl<'a> Batch<'a> {
    pub(super) fn new(connection: &'a Connection) -> duckdb::Result<Self> {
        connection.execute_batch(
            "CREATE TABLE sources (
                 path VARCHAR PRIMARY KEY, status VARCHAR NOT NULL,
                 sha256 VARCHAR NOT NULL);
             CREATE TABLE sites (
                 path VARCHAR NOT NULL, ordinal BIGINT NOT NULL,
                 module VARCHAR NOT NULL, name VARCHAR, level BIGINT NOT NULL,
                 line BIGINT NOT NULL, col BIGINT NOT NULL,
                 image BOOLEAN NOT NULL);
             CREATE TABLE forwarded (
                 path VARCHAR NOT NULL, ordinal BIGINT NOT NULL,
                 bound VARCHAR NOT NULL, name VARCHAR NOT NULL,
                 line BIGINT NOT NULL, col BIGINT NOT NULL);",
        )?;
        Ok(Self {
            sources: connection.appender("sources")?,
            sites: connection.appender("sites")?,
            forwarded: connection.appender("forwarded")?,
            rows: 0,
        })
    }

    pub(super) fn append(
        &mut self,
        path: &str,
        status: &str,
        facts: Facts,
        bytes: &[u8],
    ) -> duckdb::Result<()> {
        let digest = ring::digest::digest(&ring::digest::SHA256, bytes);
        let sha256: String = digest
            .as_ref()
            .iter()
            .map(|byte| format!("{byte:02x}"))
            .collect();
        self.sources.append_row(params![path, status, sha256])?;
        self.add_row()?;
        for (ordinal, (module, name, level, line, column, image)) in
            facts.imports.iter().enumerate()
        {
            self.sites.append_row(params![
                path, ordinal, module, name, level, line, column, image
            ])?;
            self.add_row()?;
        }
        for (ordinal, (bound, name, line, column)) in
            facts.forwarded.iter().enumerate()
        {
            self.forwarded.append_row(params![
                path, ordinal, bound, name, line, column
            ])?;
            self.add_row()?;
        }
        Ok(())
    }

    fn add_row(&mut self) -> duckdb::Result<()> {
        self.rows += 1;
        if self.rows >= BATCH_ROWS {
            self.flush()?;
        }
        Ok(())
    }

    pub(super) fn flush(&mut self) -> duckdb::Result<()> {
        self.sources.flush()?;
        self.sites.flush()?;
        self.forwarded.flush()?;
        self.rows = 0;
        Ok(())
    }
}
