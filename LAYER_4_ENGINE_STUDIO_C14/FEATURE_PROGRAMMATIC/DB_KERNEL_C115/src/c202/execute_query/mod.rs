//! EP3: admitted SQL read and transaction execution, including settlement.
use super::lifecycle::{State, Reply, ExecuteCall, Execution, Statement, failure};
use crate::database::{Connection, C202BatchError, C202Settlement, C202StatementResult};
use serde_json::{Value, json};

mod write_statement_count;
use write_statement_count::write_statement_count_allowed;

pub(super) fn execute_query(state: &mut State, caller: Option<&str>, bearer: Option<&str>, body: &[u8]) -> Reply {
    let (connection, mode, internal_batch, call) = match state.admit_execution(caller, bearer, body) {
        Ok(admitted) => admitted,
        Err(reply) => return reply,
    };
    run(connection, mode, internal_batch, call)
}

fn valid_statement(statement: &Statement) -> bool {
    !statement.sql.trim().is_empty()
}

fn result_json(result: C202StatementResult) -> Value {
    json!({"column_names":result.columns,"rows":result.rows})
}

fn execution_failure(error: C202BatchError, invocation: &str, write: Option<(&str, &str)>) -> Reply {
    let (status, reason, code, message) = match error.settlement {
        C202Settlement::PredispatchInvalid if write.is_none() => (400, "Bad Request", "invalid_input", "RO requires one valid SELECT statement"),
        C202Settlement::PredispatchInvalid => (400, "Bad Request", "invalid_input", "Invalid SQL statement"),
        C202Settlement::ConfirmedRollback if write.is_some() => (409, "Conflict", "transaction_aborted", "Database operation rolled back"),
        C202Settlement::Unknown if write.is_some() => (503, "Service Unavailable", "commit_outcome_unknown", "Database outcome uncertain; do not retry"),
        _ => (503, "Service Unavailable", "read_failed", "Database read unavailable"),
    };
    let mut reply = failure(status, reason, code, message, Some(invocation));
    if let Some((connection, transaction)) = write {
        reply.2["error"]["connection_id"] = json!(connection);
        reply.2["error"]["transaction_id"] = json!(transaction);
    }
    if let Some(index) = error.statement_index { reply.2["error"]["statement_index"] = json!(index); }
    reply
}

fn run(connection: &Connection, mode: &str, internal_batch: bool, call: ExecuteCall) -> Reply {
    let id = call.invocation_id.as_str();
    match call.execution {
        Execution::Read { statement } => {
            if mode != "RO" || internal_batch {
                return failure(403, "Forbidden", "database_grant_denied", "Read authority denied", Some(id));
            }
            if !valid_statement(&statement) {
                return failure(400, "Bad Request", "invalid_input", "Invalid SQL statement", Some(id));
            }
            match connection.c202_read(&statement.sql, &statement.parameters) {
                Ok(result) => (200, "OK", json!({"invocation_id":id,"data":result_json(result)})),
                Err(error) => execution_failure(error, id, None),
            }
        }
        Execution::Transaction { transaction_id, statements } => {
            let count_allowed = u32::try_from(statements.len())
                .is_ok_and(|count| write_statement_count_allowed(count, internal_batch));
            if transaction_id.trim().is_empty() || transaction_id.len() > 256 || !count_allowed
                || statements.iter().any(|s| !valid_statement(s))
            {
                return failure(400, "Bad Request", "invalid_input", "Invalid transaction", Some(id));
            }
            if mode != "RW" {
                return failure(403, "Forbidden", "database_grant_denied", "Write authority denied", Some(id));
            }
            let results = if internal_batch {
                let refs: Vec<_> = statements.iter().map(|s| (s.sql.as_str(), s.parameters.as_slice())).collect();
                connection.c202_batch(&refs)
            } else {
                connection.c202_write(&statements[0].sql, &statements[0].parameters)
                    .map(|committed| vec![committed.result])
            };
            match results {
                Ok(results) => (200, "OK", json!({"invocation_id":id,
                    "outcome":{"connection_id":call.connection_id,"transaction_id":transaction_id,
                        "commit_id":uuid::Uuid::new_v4().to_string(),"settlement":"committed"},
                    "results":results.into_iter().map(|r| r.map(result_json)).collect::<Vec<_>>()})),
                Err(error) => execution_failure(error, id, Some((&call.connection_id, &transaction_id))),
            }
        }
    }
}
