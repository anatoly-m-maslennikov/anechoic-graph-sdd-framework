use crate::database::Database;
use serde::Deserialize;
use serde_json::{Value, json};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Statement {
    sql: String,
    parameters: Vec<Value>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Batch {
    #[serde(rename = "instance_id")]
    _instance_id: String,
    statements: Vec<Statement>,
}

pub(crate) fn execute(database: &Database, body: &[u8]) -> (u16, Value) {
    let Ok(batch) = serde_json::from_slice::<Batch>(body) else {
        return (
            400,
            crate::results::fail("value_error", "Invalid SQL batch"),
        );
    };
    if batch.statements.is_empty() || batch.statements.len() > 256 {
        return (
            400,
            crate::results::fail("value_error", "Invalid SQL batch size"),
        );
    }
    let Ok(connection) = database.connect_project() else {
        return (
            503,
            crate::results::fail("database_unavailable", "Write connection unavailable"),
        );
    };
    let outcome = connection.transaction(|| {
        for statement in &batch.statements {
            connection.execute_project_statement(&statement.sql, &statement.parameters)?;
        }
        Ok(())
    });
    match outcome {
        Ok(()) => (200, json!({"result":{"executed":batch.statements.len()}})),
        Err(_) => (
            400,
            crate::results::fail("query_error", "Project write failed"),
        ),
    }
}
