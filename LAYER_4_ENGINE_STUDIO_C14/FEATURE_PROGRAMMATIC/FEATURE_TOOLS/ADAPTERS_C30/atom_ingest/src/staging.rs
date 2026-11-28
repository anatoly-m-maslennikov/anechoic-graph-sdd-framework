use duckdb::{Appender, Connection, params};

use crate::carrier::Carrier;

include!(concat!(env!("OUT_DIR"), "/batch_limits.rs"));

pub fn initialize(connection: &Connection) -> duckdb::Result<()> {
    connection.execute_batch(
        "CREATE TABLE parsed_files (
            source_path VARCHAR PRIMARY KEY,
            source_sha256 VARCHAR NOT NULL,
            atom_id VARCHAR,
            status VARCHAR,
            version BIGINT,
            header_yaml VARCHAR NOT NULL,
            body VARCHAR NOT NULL
        );
        CREATE TABLE failed_files (
            source_path VARCHAR PRIMARY KEY,
            source_sha256 VARCHAR,
            issue VARCHAR NOT NULL
        )",
    )
}

pub struct Batch<'a> {
    parsed: Appender<'a>,
    failed: Appender<'a>,
    rows: usize,
    bytes: usize,
}

impl<'a> Batch<'a> {
    pub fn new(connection: &'a Connection) -> duckdb::Result<Self> {
        Ok(Self {
            parsed: connection.appender("parsed_files")?,
            failed: connection.appender("failed_files")?,
            rows: 0,
            bytes: 0,
        })
    }

    pub fn append(
        &mut self,
        path: &str,
        row: Carrier<'_>,
        input_bytes: usize,
    ) -> crate::Result<()> {
        let bytes = path.len().saturating_add(input_bytes).saturating_add(128);
        if bytes > BATCH_BYTES {
            return Err(
                format!("staging row exceeds byte limit: {path}").into()
            );
        }
        if self.rows >= BATCH_ROWS || bytes > BATCH_BYTES - self.bytes {
            self.flush()?;
        }
        if let Some(issue) = row.issue {
            self.failed.append_row(params![path, row.sha256, issue])?;
        } else {
            self.parsed.append_row(params![
                path,
                row.sha256,
                row.atom_id,
                row.status,
                row.version,
                row.header.as_deref(),
                row.body.as_deref(),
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
        initialize(&connection)?;
        let valid = b"---\natom_id: AN-T-1\n---\nbody";
        {
            let mut batch = Batch::new(&connection)?;
            batch.append("a.md", parse(valid), valid.len())?;
            batch.append("b.md", parse(valid), valid.len())?;
            batch.append("bad.md", parse(b"body"), 4)?;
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
