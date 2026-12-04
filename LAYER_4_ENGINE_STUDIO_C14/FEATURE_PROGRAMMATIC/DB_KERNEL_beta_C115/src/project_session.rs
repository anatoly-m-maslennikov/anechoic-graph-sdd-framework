use crate::{database::Connection, results};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{
    io::{self, BufRead, BufReader, Read, Write},
    os::unix::net::UnixStream,
};

const FRAME_LIMIT: u64 = 8 * 1024 * 1024;

#[derive(Deserialize)]
#[serde(tag = "operation", rename_all = "snake_case", deny_unknown_fields)]
enum Command {
    Execute { sql: String, parameters: Vec<Value> },
    AdmitSelect { sql: String },
    ProducerWrite { sql: String, parameters: Vec<Value> },
    Begin,
    BeginReadOnly,
    Commit,
    Rollback,
}

fn dispatch(conn: &Connection, request: &[u8]) -> Value {
    let Ok(command) = serde_json::from_slice::<Command>(request) else {
        return results::fail("value_error", "Invalid Project session request");
    };
    let outcome = match command {
        Command::Execute { sql, parameters } => conn.query_project_statement(&sql, &parameters),
        Command::AdmitSelect { sql } => conn.columns(&sql).map(|_| json!({})),
        Command::ProducerWrite { sql, parameters } => {
            conn.execute_write(&sql, &parameters).map(|()| json!({}))
        }
        Command::Begin => conn.begin().map(|()| json!({})),
        Command::BeginReadOnly => conn.exec("BEGIN TRANSACTION READ ONLY").map(|()| json!({})),
        Command::Commit => conn.finish(Ok(json!({}))),
        Command::Rollback => conn.rollback().map(|()| json!({})),
    };
    match outcome {
        Ok(result) => json!({"result":result}),
        Err(_) => results::fail("query_error", "Project session SQL failed"),
    }
}

/// The socket owns the connection. Disconnect drops any unsettled transaction.
pub(crate) fn serve(conn: Connection, stream: &mut UnixStream) -> io::Result<()> {
    let mut reader = BufReader::new(stream.try_clone()?);
    stream.write_all(b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n")?;
    let mut frame = Vec::new();
    loop {
        frame.clear();
        if (&mut reader)
            .take(FRAME_LIMIT + 1)
            .read_until(b'\n', &mut frame)?
            == 0
        {
            return Ok(());
        }
        if frame.last() != Some(&b'\n') || frame.len() as u64 > FRAME_LIMIT {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                "Invalid session frame",
            ));
        }
        let response = dispatch(&conn, &frame);
        let data = serde_json::to_vec(&response)?;
        if data.len() as u64 >= FRAME_LIMIT {
            stream.write_all(b"{\"error\":{\"code\":\"query_error\",\"message\":\"Session result exceeds limit\"}}\n")?;
        } else {
            stream.write_all(&data)?;
            stream.write_all(b"\n")?;
        }
    }
}
