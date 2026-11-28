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
