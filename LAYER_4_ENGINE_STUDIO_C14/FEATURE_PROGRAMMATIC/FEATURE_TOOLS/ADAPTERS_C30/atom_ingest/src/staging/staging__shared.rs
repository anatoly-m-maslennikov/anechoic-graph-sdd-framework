use std::collections::HashMap;

use duckdb::{Appender, Connection, params};

use crate::carrier::Carrier;

include!(concat!(env!("OUT_DIR"), "/batch_limits.rs"));

pub(crate) const ROW_OVERHEAD_BYTES: usize = 128;

pub(crate) fn clear(connection: &Connection) -> duckdb::Result<usize> {
    Ok(connection.execute("DELETE FROM parsed_files", [])?
        + connection.execute("DELETE FROM failed_files", [])?)
}

pub(crate) fn initialize(
    connection: &Connection,
    binding: &str,
) -> crate::Result<()> {
    connection.execute_batch(
        "CREATE TABLE parsed_files (
            source_path VARCHAR PRIMARY KEY,
            source_sha256 VARCHAR NOT NULL,
            atom_id VARCHAR,
            status VARCHAR,
            version BIGINT,
            header_yaml VARCHAR NOT NULL,
            body VARCHAR NOT NULL,
            source_version VARCHAR NOT NULL
        );
        CREATE TABLE failed_files (
            source_path VARCHAR PRIMARY KEY,
            source_sha256 VARCHAR,
            issue VARCHAR NOT NULL,
            source_version VARCHAR
        )",
    )?;
    if binding.len() != 64
        || !binding.bytes().all(|byte| byte.is_ascii_hexdigit())
    {
        return Err("invalid capture binding".into());
    }
    connection.execute_batch(&format!(
        "COMMENT ON TABLE parsed_files IS '{binding}'"
    ))?;
    Ok(())
}

pub(crate) fn validate_binding(
    connection: &Connection,
    binding: &str,
) -> crate::Result<()> {
    let found = connection.query_row(
        "SELECT max(comment) FROM duckdb_tables()
         WHERE database_name = current_database() AND schema_name = 'main'
           AND table_name = 'parsed_files'",
        [],
        |row| row.get::<_, Option<String>>(0),
    )?;
    if found.as_deref() != Some(binding) {
        return Err(
            "staging database binding differs from this capture".into()
        );
    }
    Ok(())
}

pub(crate) fn checkpoint(
    connection: &Connection,
) -> crate::Result<HashMap<String, Option<String>>> {
    let mut scan = connection.prepare(
        "SELECT source_path, source_version FROM parsed_files
         UNION ALL SELECT source_path, source_version FROM failed_files",
    )?;
    let mut entries = HashMap::new();
    let mut rows = scan.query([])?;
    while let Some(row) = rows.next()? {
        if entries.insert(row.get(0)?, row.get(1)?).is_some() {
            return Err(
                "staging database contains conflicting source paths".into()
            );
        }
    }
    Ok(entries)
}

pub(crate) fn remove(
    connection: &Connection,
    path: &str,
) -> duckdb::Result<()> {
    connection
        .prepare_cached("DELETE FROM parsed_files WHERE source_path = ?")?
        .execute(params![path])?;
    connection
        .prepare_cached("DELETE FROM failed_files WHERE source_path = ?")?
        .execute(params![path])?;
    Ok(())
}

pub(crate) fn has_descendants(
    connection: &Connection,
    path: &str,
) -> duckdb::Result<bool> {
    let prefix = format!("{path}/");
    connection
        .prepare_cached(
            "SELECT EXISTS (SELECT 1 FROM parsed_files
                            WHERE starts_with(source_path, ?))
                 OR EXISTS (SELECT 1 FROM failed_files
                            WHERE starts_with(source_path, ?))",
        )?
        .query_row(params![prefix, prefix], |row| row.get(0))
}

pub(crate) fn source_aliases(
    connection: &Connection,
    path: &str,
    inode_prefix: &str,
) -> duckdb::Result<Vec<String>> {
    connection
        .prepare_cached(
            "SELECT source_path FROM parsed_files
         WHERE source_path <> ?1 AND starts_with(source_version, ?2)
         UNION ALL SELECT source_path FROM failed_files
         WHERE source_path <> ?1 AND starts_with(source_version, ?2)",
        )?
        .query_map(params![path, inode_prefix], |row| row.get(0))?
        .collect()
}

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

#[cfg(test)]
#[path = "staging__tests/staging_tests__shared.rs"]
mod tests;
