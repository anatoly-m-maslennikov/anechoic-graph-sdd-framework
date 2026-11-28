use std::collections::HashMap;

use duckdb::{Appender, Connection, params};

use crate::carrier::Carrier;

include!(concat!(env!("OUT_DIR"), "/batch_limits.rs"));

pub const ROW_OVERHEAD_BYTES: usize = 128;

pub fn initialize(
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

pub fn validate_binding(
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

pub fn checkpoint(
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

pub fn remove(connection: &Connection, path: &str) -> duckdb::Result<()> {
    connection
        .prepare_cached("DELETE FROM parsed_files WHERE source_path = ?")?
        .execute(params![path])?;
    connection
        .prepare_cached("DELETE FROM failed_files WHERE source_path = ?")?
        .execute(params![path])?;
    Ok(())
}

pub fn has_descendants(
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

pub struct Batch<'a> {
    connection: &'a Connection,
    parsed: Appender<'a>,
    failed: Appender<'a>,
    rows: usize,
    bytes: usize,
}

impl<'a> Batch<'a> {
    pub fn new(connection: &'a Connection) -> duckdb::Result<Self> {
        Ok(Self {
            connection,
            parsed: connection.appender("parsed_files")?,
            failed: connection.appender("failed_files")?,
            rows: 0,
            bytes: 0,
        })
    }

    pub fn remove(&self, path: &str) -> duckdb::Result<()> {
        remove(self.connection, path)
    }

    pub fn append(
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

    pub fn flush(&mut self) -> duckdb::Result<()> {
        self.parsed.flush()?;
        self.failed.flush()?;
        self.rows = 0;
        self.bytes = 0;
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::{Batch, initialize};
    use crate::carrier::parse;
    use duckdb::Connection;

    #[test]
    fn stages_every_path_in_its_result_table() -> crate::Result<()> {
        let connection = Connection::open_in_memory()?;
        initialize(&connection, &"0".repeat(64))?;
        let valid = b"---\natom_id: AN-T-1\n---\nbody";
        {
            let mut batch = Batch::new(&connection)?;
            batch.append("a.md", parse(valid), valid.len(), Some("v"))?;
            batch.append("b.md", parse(valid), valid.len(), Some("v"))?;
            batch.append("bad.md", parse(b"body"), 4, Some("v"))?;
            batch.flush()?;
        }
        let parsed: i64 = connection.query_row(
            "SELECT count(*) FROM parsed_files WHERE atom_id = 'AN-T-1'",
            [],
            |row| row.get(0),
        )?;
        let failed: String = connection.query_row(
            "SELECT issue FROM failed_files WHERE source_path = 'bad.md'",
            [],
            |row| row.get(0),
        )?;
        assert_eq!(parsed, 2);
        assert_eq!(failed, "CARRIER_INVALID");
        Ok(())
    }
}
