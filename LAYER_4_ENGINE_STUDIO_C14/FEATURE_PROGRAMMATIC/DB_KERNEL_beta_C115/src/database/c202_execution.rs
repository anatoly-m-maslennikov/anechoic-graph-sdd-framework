//! Native C202 execution only. This is not SQL admission or database authority.
use super::{Connection, Error, Result, ResultSet, c, native_error};
use libduckdb_sys as d;
use serde::Serialize;
use serde_json::Value;
use std::{error::Error as StdError, ffi::CStr, fmt, io};

pub(crate) const C202_REPLY_LIMIT: usize = 8 * 1024 * 1024;

#[derive(Debug, PartialEq, Serialize)]
pub(crate) struct C202StatementResult {
    #[serde(rename = "column_names")]
    pub columns: Vec<String>,
    pub rows: Vec<Vec<Value>>,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum C202Settlement {
    /// Rejected before beginning or dispatching any native statement.
    PredispatchInvalid,
    /// DuckDB confirmed ROLLBACK after dispatch; no database changes committed.
    ConfirmedRollback,
    /// BEGIN, COMMIT or ROLLBACK could not be confirmed; connection is unusable.
    Unknown,
}

#[derive(Debug)]
pub(crate) struct C202BatchError {
    pub settlement: C202Settlement,
    pub statement_index: Option<usize>,
    pub source: Error,
}
impl fmt::Display for C202BatchError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "C202 execution ({:?}): {}", self.settlement, self.source)
    }
}
impl StdError for C202BatchError {
    fn source(&self) -> Option<&(dyn StdError + 'static)> {
        Some(self.source.as_ref())
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum C202CommitReceipt {
    Confirmed,
}

#[derive(Debug, PartialEq)]
pub(crate) struct C202CommittedStatement {
    pub result: Option<C202StatementResult>,
    pub receipt: C202CommitReceipt,
}

fn failure(settlement: C202Settlement, statement_index: Option<usize>, source: Error) -> C202BatchError {
    C202BatchError { settlement, statement_index, source }
}

// C209's authenticated local RW administrator is trusted to select any
// engine-supported administrative statement. The only native type excluded is
// transaction control: C202 owns every transaction boundary. MULTI is also
// excluded because each supplied SQL string must parse to exactly one statement.
const C202_ADMIN_STATEMENTS: &[u32] = &[
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_SELECT,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_INSERT,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_UPDATE,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_EXPLAIN,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_DELETE,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_PREPARE,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_CREATE,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_EXECUTE,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_ALTER,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_COPY,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_ANALYZE,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_VARIABLE_SET,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_CREATE_FUNC,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_DROP,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_EXPORT,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_PRAGMA,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_VACUUM,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_CALL,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_SET,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_LOAD,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_RELATION,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_EXTENSION,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_LOGICAL_PLAN,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_ATTACH,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_DETACH,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_COPY_DATABASE,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_UPDATE_EXTENSIONS,
    d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_MERGE_INTO,
];

fn validate(statements: &[(&str, &[Value])]) -> std::result::Result<(), C202BatchError> {
    if statements.is_empty() {
        return Err(failure(C202Settlement::PredispatchInvalid, None, "empty C202 batch".into()));
    }
    for (index, (sql, _parameters)) in statements.iter().enumerate() {
        if sql.trim().is_empty() || c(sql).is_err() {
            return Err(failure(C202Settlement::PredispatchInvalid, Some(index), "invalid C202 statement".into()));
        }
    }
    Ok(())
}

// Count result bytes before COMMIT, leaving room for IDs, receipt and delimiters.
// Do not commit a transaction whose required rows cannot be returned.
struct ReplyBudget(usize);

impl io::Write for ReplyBudget {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        self.0 = self.0.checked_sub(bytes.len()).ok_or_else(|| io::Error::other("C202 result exceeds reply limit"))?;
        Ok(bytes.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

impl Connection {
    /// The caller has authenticated C209 authority for this connection. RO
    /// remains native read-only; the connection must not already be in a
    /// transaction or concurrently used for execution.
    pub(crate) fn c202_read(
        &self,
        sql: &str,
        parameters: &[Value],
    ) -> std::result::Result<C202StatementResult, C202BatchError> {
        validate(&[(sql, parameters)])?;
        if !self.1.get() {
            return Err(failure(C202Settlement::Unknown, None, "connection invalidated".into()));
        }
        if let Err(source) = self.exec("BEGIN TRANSACTION READ ONLY") {
            self.1.set(false);
            return Err(failure(C202Settlement::Unknown, None, source));
        }
        let buffered = (|| -> Result<C202StatementResult> {
            let stmt = self.prepare(sql, &[d::duckdb_statement_type_DUCKDB_STATEMENT_TYPE_SELECT])?;
            self.bind(&stmt, parameters)?;
            let mut result = ResultSet(unsafe { std::mem::zeroed() });
            if unsafe { d::duckdb_execute_prepared(stmt.0, &mut result.0) } != 0 {
                return Err(native_error(unsafe { d::duckdb_result_error(&mut result.0) }));
            }
            match collect(&mut result)? {
                Some(output) => Ok(output),
                None => Err("read produced no row result".into()),
            }
        })();
        // Even a successful read must settle the read-only transaction before
        // any buffered rows become visible to the caller.
        if let Err(source) = self.exec("ROLLBACK") {
            self.1.set(false);
            return Err(failure(C202Settlement::Unknown, None, source));
        }
        buffered.map_err(|source| failure(C202Settlement::ConfirmedRollback, Some(0), source))
    }

    /// Atomic ordered batch primitive for trusted C209 RW administration.
    /// Each SQL string is prepared as exactly one statement at its ordered
    /// execution point. Caller transaction statements are rejected by type;
    /// C202 owns the only BEGIN/COMMIT/ROLLBACK boundaries. DuckDB supports
    /// local ATTACH and DETACH inside that transaction, so those statements
    /// retain the same confirmed-commit receipt as other admin operations.
    pub(crate) fn c202_batch(
        &self,
        statements: &[(&str, &[Value])],
    ) -> std::result::Result<Vec<Option<C202StatementResult>>, C202BatchError> {
        validate(statements)?;
        if !self.1.get() {
            return Err(failure(C202Settlement::Unknown, None, "connection invalidated".into()));
        }
        if let Err(source) = self.exec("BEGIN TRANSACTION") {
            self.1.set(false);
            return Err(failure(C202Settlement::Unknown, None, source));
        }
        let mut buffered = Vec::with_capacity(statements.len());
        let mut reply_budget = ReplyBudget(C202_REPLY_LIMIT - 4096);
        for (index, (sql, parameters)) in statements.iter().enumerate() {
            let outcome = (|| -> Result<Option<C202StatementResult>> {
                let statement = self.prepare(sql, C202_ADMIN_STATEMENTS)?;
                self.bind(&statement, parameters)?;
                let mut result = ResultSet(unsafe { std::mem::zeroed() });
                if unsafe { d::duckdb_execute_prepared(statement.0, &mut result.0) } != 0 {
                    return Err(native_error(unsafe { d::duckdb_result_error(&mut result.0) }));
                }
                let output = collect(&mut result)?;
                serde_json::to_writer(&mut reply_budget, &output)?;
                Ok(output)
            })();
            match outcome {
                Ok(output) => buffered.push(output),
                Err(source) => {
                    return match self.exec("ROLLBACK") {
                        Ok(()) => Err(failure(C202Settlement::ConfirmedRollback, Some(index), source)),
                        Err(rollback_error) => {
                            self.1.set(false);
                            Err(failure(C202Settlement::Unknown, Some(index),
                                format!("statement failed: {source}; rollback unconfirmed: {rollback_error}").into()))
                        }
                    };
                }
            }
        }
        // A failed COMMIT remains unknown even if a subsequent ROLLBACK
        // succeeds: the commit may already have taken effect.
        if let Err(source) = self.exec("COMMIT") {
            self.1.set(false);
            return Err(failure(C202Settlement::Unknown, None, source));
        }
        Ok(buffered)
    }

    /// Single-statement direct RW primitive. Its receipt exists only after
    /// the service-owned COMMIT is confirmed.
    pub(crate) fn c202_write(
        &self,
        sql: &str,
        parameters: &[Value],
    ) -> std::result::Result<C202CommittedStatement, C202BatchError> {
        let mut results = self.c202_batch(&[(sql, parameters)])?;
        Ok(C202CommittedStatement {
            result: results.pop().expect("one result for one statement"),
            receipt: C202CommitReceipt::Confirmed,
        })
    }
}

fn collect(result: &mut ResultSet) -> Result<Option<C202StatementResult>> {
    let kind = unsafe { d::duckdb_result_return_type(result.0) };
    match kind {
        d::duckdb_result_type_DUCKDB_RESULT_TYPE_NOTHING
        | d::duckdb_result_type_DUCKDB_RESULT_TYPE_CHANGED_ROWS => Ok(None),
        d::duckdb_result_type_DUCKDB_RESULT_TYPE_QUERY_RESULT => {
            let count = unsafe { d::duckdb_column_count(&mut result.0) };
            let mut columns = Vec::with_capacity(count as usize);
            for index in 0..count {
                let ptr = unsafe { d::duckdb_column_name(&mut result.0, index) };
                if ptr.is_null() {
                    return Err("missing result column name".into());
                }
                columns.push(unsafe { CStr::from_ptr(ptr) }.to_str()?.to_owned());
            }
            let rows = crate::output::rows(&mut result.0, true)?;
            Ok(Some(C202StatementResult { columns, rows }))
        }
        _ => Err("invalid native result type".into()),
    }
}
