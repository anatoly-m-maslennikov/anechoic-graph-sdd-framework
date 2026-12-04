mod retained_stream;

use libduckdb_sys as d;
use serde_json::{Value, json};
use std::{
    ffi::{CStr, CString},
    ptr,
};

type Error = Box<dyn std::error::Error + Send + Sync>;
pub(crate) type Result<T> = std::result::Result<T, Error>;
fn error() -> Error {
    "database operation failed".into()
}
fn c(s: &str) -> Result<CString> {
    Ok(CString::new(s)?)
}

pub struct Database(d::duckdb_database);
unsafe impl Send for Database {}
unsafe impl Sync for Database {}
impl Database {
    pub fn open(path: &str, extension_dir: &str) -> Result<Self> {
        Self::open_with_access(path, extension_dir, false)
    }

    pub fn open_read_only(path: &str, extension_dir: &str) -> Result<Self> {
        Self::open_with_access(path, extension_dir, true)
    }

    fn open_with_access(path: &str, extension_dir: &str, read_only: bool) -> Result<Self> {
        unsafe {
            let mut config = ptr::null_mut();
            if d::duckdb_create_config(&mut config) != 0 {
                return Err(error());
            }
            for (key, value) in [
                ("extension_directory", extension_dir),
                ("autoinstall_known_extensions", "false"),
                ("autoload_known_extensions", "false"),
            ] {
                if d::duckdb_set_config(config, c(key)?.as_ptr(), c(value)?.as_ptr()) != 0 {
                    d::duckdb_destroy_config(&mut config);
                    return Err(error());
                }
            }
            if read_only
                && d::duckdb_set_config(
                    config,
                    c("access_mode")?.as_ptr(),
                    c("READ_ONLY")?.as_ptr(),
                ) != 0
            {
                d::duckdb_destroy_config(&mut config);
                return Err(error());
            }
            let mut db = ptr::null_mut();
            let mut message = ptr::null_mut();
            let status = d::duckdb_open_ext(c(path)?.as_ptr(), &mut db, config, &mut message);
            d::duckdb_destroy_config(&mut config);
            if !message.is_null() {
                d::duckdb_free(message.cast());
            }
            if status != 0 {
                return Err(error());
            }
            Ok(Self(db))
        }
    }
    pub fn connect(&self) -> Result<Connection> {
        let mut p = ptr::null_mut();
        if unsafe { d::duckdb_connect(self.0, &mut p) } != 0 {
            return Err(error());
        }
        Ok(Connection(p, std::cell::Cell::new(true)))
    }
}
impl Drop for Database {
    fn drop(&mut self) {
        unsafe { d::duckdb_close(&mut self.0) }
    }
}
#[derive(Default)]
pub(crate) struct TransactionTrace {
    pub commit: Option<bool>,
    pub rollback: Option<bool>,
    pub writer_poisoned: Option<bool>,
}

pub struct Connection(d::duckdb_connection, std::cell::Cell<bool>);
unsafe impl Send for Connection {}
impl Drop for Connection {
    fn drop(&mut self) {
        unsafe { d::duckdb_disconnect(&mut self.0) }
    }
}
struct Statement(d::duckdb_prepared_statement);
impl Drop for Statement {
    fn drop(&mut self) {
        unsafe { d::duckdb_destroy_prepare(&mut self.0) }
    }
}
fn native_error(message: *const std::ffi::c_char) -> Error {
    if message.is_null() {
        return error();
    }
    unsafe { CStr::from_ptr(message) }
        .to_string_lossy()
        .into_owned()
        .into()
}
struct ResultSet(d::duckdb_result);
impl Drop for ResultSet {
    fn drop(&mut self) {
        unsafe { d::duckdb_destroy_result(&mut self.0) }
    }
}
impl Connection {
    pub fn exec(&self, sql: &str) -> Result<()> {
        if !self.1.get() {
            return Err(error());
        }
        if unsafe { d::duckdb_query(self.0, c(sql)?.as_ptr(), ptr::null_mut()) } != 0 {
            return Err(error());
        }
        Ok(())
    }
    fn prepare(&self, sql: &str, allowed: &[u32]) -> Result<Statement> {
        unsafe {
            let mut extracted = ptr::null_mut();
            let count = d::duckdb_extract_statements(self.0, c(sql)?.as_ptr(), &mut extracted);
            if count != 1 {
                if !extracted.is_null() {
                    d::duckdb_destroy_extracted(&mut extracted);
                }
                return Err(error());
            }
            let mut stmt = ptr::null_mut();
            let status = d::duckdb_prepare_extracted_statement(self.0, extracted, 0, &mut stmt);
            d::duckdb_destroy_extracted(&mut extracted);
            if status != 0 {
                if stmt.is_null() {
                    return Err(error());
                }
                let invalid = Statement(stmt);
                return Err(native_error(d::duckdb_prepare_error(invalid.0)));
            }
            let stmt = Statement(stmt);
            if !allowed.contains(&d::duckdb_prepared_statement_type(stmt.0)) {
                return Err(error());
            }
            Ok(stmt)
        }
    }
    pub fn statement_count(&self, sql: &str) -> Result<u64> {
        let mut extracted = ptr::null_mut();
        let count =
            unsafe { d::duckdb_extract_statements(self.0, c(sql)?.as_ptr(), &mut extracted) };
        if !extracted.is_null() {
            unsafe { d::duckdb_destroy_extracted(&mut extracted) };
        }
        Ok(count)
    }
    pub fn read(&self, sql: &str) -> Result<Vec<Vec<Value>>> {
        self.read_params(sql, &[])
    }
    pub fn read_params(&self, sql: &str, parameters: &[Value]) -> Result<Vec<Vec<Value>>> {
        self.read_only(sql, parameters, false)
    }
    pub fn read_workbench(&self, sql: &str, parameters: &[Value]) -> Result<Vec<Vec<Value>>> {
        self.read_only(sql, parameters, true)
    }
    fn read_only(
        &self,
        sql: &str,
        parameters: &[Value],
        workbench: bool,
    ) -> Result<Vec<Vec<Value>>> {
        self.exec("BEGIN TRANSACTION READ ONLY")?;
        let result = self.read_values(sql, parameters, workbench);
        if self.exec("ROLLBACK").is_err() {
            self.1.set(false);
            return Err(error());
        }
        result
    }
    pub fn read_in_transaction(&self, sql: &str) -> Result<Vec<Vec<Value>>> {
        self.read_params_in_transaction(sql, &[])
    }
    pub fn read_params_in_transaction(
        &self,
        sql: &str,
        parameters: &[Value],
    ) -> Result<Vec<Vec<Value>>> {
        self.read_values(sql, parameters, false)
    }
    // The visitor must finish before issuing another statement on this connection.
    pub(crate) fn scan_in_transaction(
        &self,
        sql: &'static str,
        parameters: &[Value],
        visit: impl FnMut(Vec<Value>) -> Result<()>,
    ) -> Result<()> {
        let stmt = self.prepare(sql, &[1])?;
        self.bind(&stmt, parameters)?;
        let mut result = ResultSet(unsafe { std::mem::zeroed() });
        if unsafe { d::duckdb_execute_prepared_streaming(stmt.0, &mut result.0) } != 0 {
            return Err(native_error(unsafe {
                d::duckdb_result_error(&mut result.0)
            }));
        }
        if !unsafe { d::duckdb_result_is_streaming(result.0) } {
            return Err("native projection scan requires a streaming result".into());
        }
        crate::output::visit_stream(&mut result.0, visit)?;
        let message = unsafe { d::duckdb_result_error(&mut result.0) };
        if !message.is_null() {
            return Err(native_error(message));
        }
        Ok(())
    }
    fn read_values(
        &self,
        sql: &str,
        parameters: &[Value],
        workbench: bool,
    ) -> Result<Vec<Vec<Value>>> {
        let stmt = self.prepare(sql, &[1])?;
        self.bind(&stmt, parameters)?;
        let mut result = ResultSet(unsafe { std::mem::zeroed() });
        if unsafe { d::duckdb_execute_prepared(stmt.0, &mut result.0) } != 0 {
            return Err(native_error(unsafe {
                d::duckdb_result_error(&mut result.0)
            }));
        }
        crate::output::rows(&mut result.0, workbench)
    }
    pub fn columns(&self, sql: &str) -> Result<Vec<(String, String)>> {
        let stmt = self.prepare(sql, &[1])?;
        let count = unsafe { d::duckdb_prepared_statement_column_count(stmt.0) };
        let mut columns = Vec::new();
        for index in 0..count {
            let ptr = unsafe { d::duckdb_prepared_statement_column_name(stmt.0, index) };
            if ptr.is_null() {
                return Err(error());
            }
            let name = unsafe { CStr::from_ptr(ptr).to_str().map(str::to_owned) };
            unsafe {
                d::duckdb_free(ptr.cast_mut().cast());
            }
            let kind = match unsafe { d::duckdb_prepared_statement_column_type(stmt.0, index) } {
                1 => "BOOLEAN",
                2 => "TINYINT",
                3 => "SMALLINT",
                4 => "INTEGER",
                5 => "BIGINT",
                6 => "UTINYINT",
                7 => "USMALLINT",
                8 => "UINTEGER",
                9 => "UBIGINT",
                10 => "FLOAT",
                11 => "DOUBLE",
                12 => "TIMESTAMP",
                13 => "DATE",
                14 => "TIME",
                16 => "HUGEINT",
                17 => {
                    let alias = unsafe {
                        let mut ty =
                            d::duckdb_prepared_statement_column_logical_type(stmt.0, index);
                        let ptr = d::duckdb_logical_type_get_alias(ty);
                        let alias = (!ptr.is_null())
                            .then(|| CStr::from_ptr(ptr).to_string_lossy().into_owned());
                        d::duckdb_free(ptr.cast());
                        d::duckdb_destroy_logical_type(&mut ty);
                        alias
                    };
                    columns.push((name?, alias.unwrap_or_else(|| "VARCHAR".to_owned())));
                    continue;
                }
                18 => "BLOB",
                19 => {
                    let kind = unsafe {
                        let mut ty =
                            d::duckdb_prepared_statement_column_logical_type(stmt.0, index);
                        let width = d::duckdb_decimal_width(ty);
                        let scale = d::duckdb_decimal_scale(ty);
                        d::duckdb_destroy_logical_type(&mut ty);
                        format!("DECIMAL({width},{scale})")
                    };
                    columns.push((name?, kind));
                    continue;
                }
                20 => "TIMESTAMP_S",
                21 => "TIMESTAMP_MS",
                22 => "TIMESTAMP_NS",
                31 => "TIMESTAMP WITH TIME ZONE",
                32 => "UHUGEINT",
                39 => "TIME_NS",
                36 => "\"NULL\"",
                24 | 25 | 26 | 33 => {
                    let description = self.read_in_transaction(&format!("DESCRIBE {sql}"))?;
                    return description
                        .into_iter()
                        .map(|entry| {
                            Ok((
                                entry[0].as_str().ok_or_else(error)?.to_owned(),
                                entry[1].as_str().ok_or_else(error)?.to_owned(),
                            ))
                        })
                        .collect();
                }
                _ => return Err("unsupported result type".into()),
            };
            columns.push((name?, kind.to_owned()));
        }
        Ok(columns)
    }
    #[cfg(test)]
    pub fn retain(&self, sql: &str, id: &str, preview: Option<u64>) -> Result<(Vec<Value>, u64)> {
        if !crate::results::valid_id(id) {
            return Err(error());
        }
        let temp = format!("snapshot_{id}");
        let table = format!("workbench_results.query_{id}");
        let ordinal = format!("__workbench_snapshot_{id}");
        self.exec("BEGIN TRANSACTION READ ONLY")?;
        let captured = (|| {
            let columns = self.columns(sql)?;
            self.exec(&format!("CREATE TEMP TABLE {temp} AS {sql}"))?;
            Ok(columns)
        })();
        let columns = match captured {
            Ok(columns) => {
                if self.exec("COMMIT").is_err() {
                    if self.exec("ROLLBACK").is_err() {
                        self.1.set(false);
                    }
                    return Err(error());
                }
                columns
            }
            Err(e) => {
                if self.exec("ROLLBACK").is_err() {
                    self.1.set(false);
                }
                return Err(e);
            }
        };
        let limit = preview.map(|n| format!(" LIMIT {n}")).unwrap_or_default();
        let saved = self.transaction(|| {
            self.exec(&format!(
                "CREATE TABLE {table} AS SELECT row_number() OVER () AS {ordinal}, * FROM {temp}{limit}"
            ))?;
            self.execute_write("INSERT INTO c115_private.owned_results VALUES (?)", &[json!(id)])?;
            self.retained_metadata(&table, &columns)
        });
        let cleaned = self.exec(&format!("DROP TABLE {temp}"));
        let metadata = saved?;
        if cleaned.is_err() {
            let _ = self.transaction(|| self.remove_retained(id));
            return Err(error());
        }
        Ok(metadata)
    }

    pub fn remove_retained(&self, id: &str) -> Result<()> {
        if !crate::results::valid_id(id) {
            return Err(error());
        }
        self.exec(&format!(
            "DROP TABLE IF EXISTS workbench_results.query_{id}"
        ))?;
        self.execute_write(
            "DELETE FROM c115_private.owned_results WHERE physical_id = ?",
            &[json!(id)],
        )
    }

    pub fn refresh_retained(
        &self,
        sql: &str,
        physical_id: &str,
        preview: Option<u64>,
    ) -> Result<(Vec<Value>, u64)> {
        let columns = self.columns(sql)?;
        let stage = format!("workbench_results.stage_{physical_id}");
        let table = format!("workbench_results.query_{physical_id}");
        let ordinal = format!("__workbench_snapshot_{physical_id}");
        let limit = preview.map(|n| format!(" LIMIT {n}")).unwrap_or_default();
        let temp = format!("snapshot_{physical_id}");
        self.exec(&format!("CREATE TEMP TABLE {temp} AS {sql}"))?;
        self.exec(&format!(
            "CREATE TABLE {stage} AS SELECT row_number() OVER () AS {ordinal}, * FROM {temp}{limit}"
        ))?;
        self.exec(&format!("DROP TABLE {temp}"))?;
        let metadata = self.retained_metadata(&stage, &columns)?;
        self.exec(&format!("DROP TABLE {table}"))?;
        self.exec(&format!(
            "ALTER TABLE {stage} RENAME TO query_{physical_id}"
        ))?;
        Ok(metadata)
    }

    fn retained_metadata(
        &self,
        table: &str,
        columns: &[(String, String)],
    ) -> Result<(Vec<Value>, u64)> {
        let stored = self.columns(&format!("SELECT * FROM {table} LIMIT 0"))?;
        if stored.len() != columns.len() + 1 {
            return Err(error());
        }
        let mut expressions = Vec::new();
        for ((name, _), (_, kind)) in stored.iter().skip(1).zip(columns) {
            let quoted = format!("\"{}\"", name.replace('"', "\"\""));
            let mut condition = format!("{quoted} IS NOT NULL");
            if kind == "VARCHAR" || kind.starts_with("ENUM(") {
                condition.push_str(&format!(" AND {quoted}::VARCHAR != ''"));
            } else if kind == "JSON" {
                condition.push_str(&format!(
                    " AND json({quoted})::VARCHAR NOT IN ('null', '\"\"', '[]', '{{}}')"
                ));
            } else if kind.ends_with(']') {
                condition.push_str(&format!(" AND len({quoted}) > 0"));
            } else if kind.starts_with("MAP(") {
                condition.push_str(&format!(" AND cardinality({quoted}) > 0"));
            }
            expressions.push(format!(
                "count(*) = 0 OR count(*) FILTER (WHERE {condition}) > 0"
            ));
        }
        let suffix = if expressions.is_empty() {
            String::new()
        } else {
            format!(", {}", expressions.join(", "))
        };
        let rows = self.read_in_transaction(&format!("SELECT count(*){suffix} FROM {table}"))?;
        let row = rows.first().ok_or_else(error)?;
        let count = row.first().and_then(Value::as_u64).ok_or_else(error)?;
        let result = columns
            .iter()
            .enumerate()
            .map(|(i, (name, kind))| json!({"name":name,"type":kind,"has_values":row[i+1]}))
            .collect();
        Ok((result, count))
    }

    pub fn write(
        &self,
        statements: &[crate::SqlStatement],
        before_commit: impl FnOnce(),
    ) -> Result<()> {
        self.transaction(|| {
            for item in statements {
                self.execute_write(&item.sql, &item.parameters)?;
            }
            before_commit();
            Ok(())
        })
    }

    pub fn execute_write(&self, sql: &str, parameters: &[Value]) -> Result<()> {
        let stmt = self.prepare(sql, &[2, 3, 5, 7, 9, 15, 30])?;
        self.bind(&stmt, parameters)?;
        let mut result = ResultSet(unsafe { std::mem::zeroed() });
        if unsafe { d::duckdb_execute_prepared(stmt.0, &mut result.0) } != 0 {
            return Err(native_error(unsafe {
                d::duckdb_result_error(&mut result.0)
            }));
        }
        Ok(())
    }

    fn bind(&self, stmt: &Statement, parameters: &[Value]) -> Result<()> {
        if unsafe { d::duckdb_nparams(stmt.0) } != parameters.len() as u64 {
            return Err(error());
        }
        for (i, val) in parameters.iter().enumerate() {
            unsafe {
                let n = (i + 1) as u64;
                let rc = match val {
                    Value::Null => d::duckdb_bind_null(stmt.0, n),
                    Value::Bool(v) => d::duckdb_bind_boolean(stmt.0, n, *v),
                    Value::Number(v) if v.is_i64() => {
                        d::duckdb_bind_int64(stmt.0, n, v.as_i64().unwrap())
                    }
                    Value::Number(v) if v.is_u64() => {
                        d::duckdb_bind_uint64(stmt.0, n, v.as_u64().unwrap())
                    }
                    Value::Number(v) => {
                        d::duckdb_bind_double(stmt.0, n, v.as_f64().ok_or_else(error)?)
                    }
                    Value::String(v) => {
                        d::duckdb_bind_varchar_length(stmt.0, n, v.as_ptr().cast(), v.len() as u64)
                    }
                    Value::Array(_) | Value::Object(_) => {
                        crate::values::bind_structured(stmt.0, n, val)?;
                        0
                    }
                };
                if rc != 0 {
                    return Err(error());
                }
            }
        }
        Ok(())
    }

    pub fn table_names(&self, sql: &str) -> Option<std::collections::BTreeSet<String>> {
        let sql = c(sql).ok()?;
        unsafe {
            let mut list = d::duckdb_get_table_names(self.0, sql.as_ptr(), false);
            if list.is_null() {
                return None;
            }
            let names = (0..d::duckdb_get_list_size(list))
                .map(|i| {
                    let mut name = d::duckdb_get_list_child(list, i);
                    let ptr = d::duckdb_get_varchar(name);
                    let value = (!ptr.is_null())
                        .then(|| CStr::from_ptr(ptr).to_string_lossy().to_lowercase());
                    d::duckdb_free(ptr.cast());
                    d::duckdb_destroy_value(&mut name);
                    value
                })
                .collect();
            d::duckdb_destroy_value(&mut list);
            names
        }
    }

    pub fn transaction<T>(&self, execute: impl FnOnce() -> Result<T>) -> Result<T> {
        self.begin()?;
        self.finish(execute())
    }

    pub fn begin(&self) -> Result<()> {
        self.exec("BEGIN TRANSACTION")
    }

    pub fn rollback(&self) -> Result<()> {
        self.exec("ROLLBACK").inspect_err(|_| self.1.set(false))
    }

    pub(crate) fn rollback_observed(&self, trace: &mut TransactionTrace) -> Result<()> {
        let attempted = self.1.get();
        let result = self.rollback();
        trace.rollback = attempted.then_some(result.is_ok());
        trace.writer_poisoned = Some(!self.1.get());
        result
    }

    pub fn finish<T>(&self, result: Result<T>) -> Result<T> {
        self.finish_observed(result, &mut TransactionTrace::default())
    }

    pub(crate) fn finish_observed<T>(
        &self,
        result: Result<T>,
        trace: &mut TransactionTrace,
    ) -> Result<T> {
        let result = match result {
            Ok(value) => {
                let attempted = self.1.get();
                let committed = self.exec("COMMIT").is_ok();
                trace.commit = attempted.then_some(committed);
                if !committed {
                    let attempted = self.1.get();
                    let rolled_back = self.rollback().is_ok();
                    trace.rollback = attempted.then_some(rolled_back);
                    Err(error())
                } else {
                    Ok(value)
                }
            }
            Err(e) => {
                let attempted = self.1.get();
                let rolled_back = self.exec("ROLLBACK").is_ok();
                trace.rollback = attempted.then_some(rolled_back);
                if !rolled_back {
                    self.1.set(false);
                    Err(error())
                } else {
                    Err(e)
                }
            }
        };
        trace.writer_poisoned = Some(!self.1.get());
        result
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn replacement_scan_qualified_result_probe() -> Result<()> {
        unsafe extern "C" fn observe(
            _info: d::duckdb_replacement_scan_info,
            name: *const std::ffi::c_char,
            data: *mut std::ffi::c_void,
        ) {
            let values = unsafe { &*(data.cast::<std::sync::Mutex<Vec<String>>>()) };
            if let Ok(mut values) = values.lock() {
                values.push(
                    unsafe { CStr::from_ptr(name) }
                        .to_string_lossy()
                        .into_owned(),
                );
            }
        }
        let values = Box::new(std::sync::Mutex::new(Vec::<String>::new()));
        let db = Database::open(":memory:", "")?;
        unsafe {
            d::duckdb_add_replacement_scan(
                db.0,
                Some(observe),
                (&*values as *const std::sync::Mutex<Vec<String>>)
                    .cast_mut()
                    .cast(),
                None,
            );
        }
        let conn = db.connect()?;
        conn.exec("CREATE SCHEMA workbench_results; CREATE SCHEMA other")?;
        assert!(
            conn.read("SELECT * FROM workbench_results.query_probe")
                .is_err()
        );
        assert!(conn.read("SELECT * FROM other.query_probe").is_err());
        let observed = values.lock().map_err(|_| "probe lock failed")?.clone();
        println!("qualified_result_replacement_names={observed:?}");
        assert_eq!(observed, vec!["query_probe", "query_probe"]);
        Ok(())
    }

    #[test]
    #[ignore = "requires an explicitly supplied Python generation"]
    fn read_only_real_generation_baseline_probe() -> Result<()> {
        let path = std::env::var("C115_TEST_PYTHON_GENERATION")?;
        let extension = std::env::var("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY")?;
        let source = Database::open_read_only(&path, &extension)?;
        let conn = source.connect()?;
        conn.exec("LOAD duckpgq")?;
        let count = conn.read("SELECT count(*) FROM atoms")?;
        let columns = conn.read("SELECT schema_name, table_name, column_name, data_type FROM duckdb_columns() WHERE database_name = current_database() AND internal = false ORDER BY 1, 2, column_index")?;
        let views = conn.read("SELECT schema_name, view_name, sql FROM duckdb_views() WHERE database_name = current_database() AND internal = false ORDER BY 1, 2")?;
        println!(
            "baseline atoms={count:?} columns={} views={}",
            columns.len(),
            views.len()
        );
        Ok(())
    }

    #[test]
    #[ignore = "requires an explicitly supplied Python generation"]
    fn path_neutral_copy_real_generation_probe() -> Result<()> {
        let path = std::env::var("C115_TEST_PYTHON_GENERATION")?;
        let extension = std::env::var("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY")?;
        let source = Database::open_read_only(&path, &extension)?;
        let original = source.connect()?;
        original.exec("LOAD duckpgq")?;
        let count = original.read("SELECT count(*) FROM atoms")?;
        let columns_sql = "SELECT schema_name, table_name, column_name, data_type FROM duckdb_columns() WHERE database_name = current_database() AND internal = false ORDER BY 1, 2, column_index";
        let columns = original.read(columns_sql)?;
        let views_sql = "SELECT schema_name, view_name, sql FROM duckdb_views() WHERE database_name = current_database() AND internal = false ORDER BY 1, 2";
        let views = original.read(views_sql)?;
        let scratch = Database::open(":memory:", &extension)?;
        let conn = scratch.connect()?;
        conn.exec("LOAD duckpgq")?;
        conn.exec(&format!(
            "ATTACH '{}' AS generation (READ_ONLY)",
            path.replace('\'', "''")
        ))?;
        let mut result = ResultSet(unsafe { std::mem::zeroed() });
        let copy = c("COPY FROM DATABASE generation TO memory")?;
        if unsafe { d::duckdb_query(conn.0, copy.as_ptr(), &mut result.0) } != 0 {
            return Err(native_error(unsafe {
                d::duckdb_result_error(&mut result.0)
            }));
        }
        drop(result);
        conn.exec("DETACH generation")?;
        conn.exec("SET secret_directory = ''; SET enable_external_access = false; SET lock_configuration = true")?;
        assert_eq!(conn.read("SELECT count(*) FROM atoms")?, count);
        assert_eq!(conn.read(columns_sql)?, columns);
        assert_eq!(conn.read(views_sql)?, views);
        assert!(
            conn.read("SELECT path FROM duckdb_databases() WHERE path IS NOT NULL")?
                .is_empty()
        );
        let absolute_settings = conn.read(
            "SELECT name FROM duckdb_settings() WHERE starts_with(value, '/') ORDER BY name",
        )?;
        if !absolute_settings.is_empty() {
            return Err(format!("absolute settings visible: {absolute_settings:?}").into());
        }
        let actual = std::fs::canonicalize(&path)?;
        let actual = actual.to_str().ok_or("invalid canonical path")?;
        let leaks = conn.read_params(
            "SELECT count(*) FROM duckdb_views() WHERE contains(coalesce(sql, ''), ?)",
            &[json!(actual)],
        )?;
        assert_eq!(leaks, vec![vec![json!(0)]]);
        println!(
            "copy atoms={count:?} columns={} views={} absolute_settings={} canonical_path_views=0",
            columns.len(),
            views.len(),
            absolute_settings.len()
        );
        Ok(())
    }

    #[test]
    fn path_neutral_copy_catalog_probe() -> Result<()> {
        let dir = tempfile::tempdir()?;
        let path = dir.path().join("generation.duckdb");
        let path = path.to_str().ok_or("invalid generation path")?;
        {
            let db = Database::open(path, "")?;
            let conn = db.connect()?;
            conn.exec("CREATE SCHEMA admitted; CREATE TABLE admitted.facts(id INTEGER, amount DECIMAL(18,3), tags VARCHAR[], nested STRUCT(x INTEGER)); INSERT INTO admitted.facts VALUES (1, 12.345, ['a', NULL], {'x': 2}), (2, NULL, NULL, NULL); CREATE VIEW main.atoms AS SELECT * FROM admitted.facts")?;
        }
        let scratch = Database::open(":memory:", "")?;
        let conn = scratch.connect()?;
        conn.exec(&format!(
            "ATTACH '{}' AS generation (READ_ONLY)",
            path.replace('\'', "''")
        ))?;
        conn.exec("COPY FROM DATABASE generation TO memory")?;
        conn.exec("DETACH generation")?;
        conn.exec("CREATE SCHEMA workbench_results; CREATE TABLE workbench_results.query_abc AS SELECT 42 AS value")?;
        conn.exec("SET enable_external_access = false; SET lock_configuration = true")?;
        assert_eq!(conn.read("SELECT id, amount::VARCHAR, tags[1], nested.x, value FROM atoms CROSS JOIN workbench_results.query_abc ORDER BY id")?, vec![vec![json!(1),json!("12.345"),json!("a"),json!(2),json!(42)],vec![json!(2),Value::Null,Value::Null,Value::Null,json!(42)]]);
        assert!(
            conn.read("INSERT INTO admitted.facts VALUES (3, NULL, NULL, NULL)")
                .is_err()
        );
        assert!(conn.read("SELECT * FROM read_csv('/etc/passwd')").is_err());
        assert!(
            conn.read("SELECT path FROM duckdb_databases() WHERE path IS NOT NULL")?
                .is_empty()
        );
        let setting =
            conn.read("SELECT value FROM duckdb_settings() WHERE name = 'secret_directory'")?;
        assert_eq!(setting.len(), 1);
        assert!(
            std::path::Path::new(setting[0][0].as_str().ok_or("missing secret directory")?)
                .is_absolute()
        );
        Ok(())
    }

    #[test]
    fn attached_generation_and_result_store_expose_path_in_database_metadata() -> Result<()> {
        let dir = tempfile::tempdir()?;
        let path = dir.path().join("generation.duckdb");
        let path = path.to_str().ok_or("invalid generation path")?;
        {
            let generation = Database::open(path, "")?;
            let writer = generation.connect()?;
            writer.exec(
                "CREATE TABLE atoms(reference VARCHAR); INSERT INTO atoms VALUES ('AN-S-001')",
            )?;
        }
        let scratch = Database::open(":memory:", "")?;
        let reader = scratch.connect()?;
        reader.exec(&format!(
            "ATTACH '{}' AS generation (READ_ONLY)",
            path.replace('\'', "''")
        ))?;
        reader.exec("CREATE SCHEMA workbench_results; CREATE TABLE workbench_results.query_abc AS SELECT 42 AS value")?;
        reader.exec("SET search_path = 'memory.main,generation.main'; SET enable_external_access = false; SET lock_configuration = true")?;
        assert_eq!(
            reader.read(
                "SELECT reference, value FROM atoms CROSS JOIN workbench_results.query_abc"
            )?,
            vec![vec![json!("AN-S-001"), json!(42)]]
        );
        assert!(
            reader
                .read("INSERT INTO workbench_results.query_abc VALUES (1)")
                .is_err()
        );
        assert!(
            reader
                .read("SELECT * FROM read_csv('/etc/passwd')")
                .is_err()
        );
        let canonical = std::fs::canonicalize(path)?;
        assert_eq!(
            reader
                .read("SELECT path FROM duckdb_databases() WHERE database_name = 'generation'")?,
            vec![vec![json!(
                canonical.to_str().ok_or("invalid canonical path")?
            )]]
        );
        Ok(())
    }

    #[test]
    fn read_only_generations_remain_independent_and_refuse_writes() -> Result<()> {
        if let Some(path) = std::env::var_os("C115_TEST_PYTHON_GENERATION") {
            let path = path.into_string().map_err(|_| "invalid fixture path")?;
            let db = Database::open_read_only(&path, "")?;
            let reader = db.connect()?;
            assert_eq!(
                reader.read("SELECT reference FROM atoms ORDER BY reference")?,
                vec![vec![json!("AN-S-001")]]
            );
            assert!(
                reader
                    .exec("CREATE TABLE forbidden (value INTEGER)")
                    .is_err()
            );
            let scratch = Database::open(":memory:", "")?;
            let result_store = scratch.connect()?;
            result_store.exec("CREATE SCHEMA workbench_results")?;
            result_store.exec("CREATE SCHEMA c115_private")?;
            result_store.exec(
                "CREATE TABLE c115_private.owned_results (physical_id VARCHAR PRIMARY KEY)",
            )?;
            let result_id = "a".repeat(32);
            let (_, count) = reader.retain_streamed(
                &scratch,
                "SELECT reference FROM atoms ORDER BY reference",
                &result_id,
                None,
            )?;
            assert_eq!(count, 1);
            let result_sql = format!("SELECT reference FROM workbench_results.query_{result_id}");
            assert_eq!(
                result_store.read(&result_sql)?,
                vec![vec![json!("AN-S-001")]]
            );
            assert!(reader.read(&result_sql).is_err());
            println!("python_generation_read_and_write_refusal: verified");
        }
        let dir = tempfile::tempdir()?;
        let missing = dir.path().join("missing.duckdb");
        assert!(Database::open_read_only(missing.to_str().ok_or("invalid path")?, "").is_err());
        assert!(!missing.exists());
        let old_path = dir.path().join("old.duckdb");
        let new_path = dir.path().join("new.duckdb");
        for (path, value) in [(&old_path, 41), (&new_path, 42)] {
            let db = Database::open(path.to_str().ok_or("invalid path")?, "")?;
            let conn = db.connect()?;
            conn.exec("CREATE TABLE generation (value INTEGER)")?;
            conn.exec(&format!("INSERT INTO generation VALUES ({value})"))?;
        }
        let old = Database::open_read_only(old_path.to_str().ok_or("invalid path")?, "")?;
        let old_reader = old.connect()?;
        let new = Database::open_read_only(new_path.to_str().ok_or("invalid path")?, "")?;
        let new_reader = new.connect()?;
        assert_eq!(
            old_reader.read("SELECT value FROM generation")?,
            vec![vec![json!(41)]]
        );
        assert_eq!(
            new_reader.read("SELECT value FROM generation")?,
            vec![vec![json!(42)]]
        );
        assert!(
            old_reader
                .exec("INSERT INTO generation VALUES (99)")
                .is_err()
        );
        assert!(
            new_reader
                .exec("CREATE TABLE forbidden (value INTEGER)")
                .is_err()
        );
        assert_eq!(
            old_reader.read("SELECT value FROM generation")?,
            vec![vec![json!(41)]]
        );
        Ok(())
    }

    #[test]
    fn diagnostic_transaction_status_tracks_real_native_returns() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        conn.begin()?;
        conn.exec("CREATE TABLE committed_example (n INTEGER)")?;
        let mut commit = TransactionTrace::default();
        conn.finish_observed(Ok(()), &mut commit)?;
        assert_eq!(
            (commit.commit, commit.rollback, commit.writer_poisoned),
            (Some(true), None, Some(false))
        );

        conn.begin()?;
        conn.exec("INSERT INTO committed_example VALUES (1)")?;
        let mut rollback = TransactionTrace::default();
        assert!(
            conn.finish_observed::<()>(Err("forced".into()), &mut rollback)
                .is_err()
        );
        assert_eq!(
            (rollback.commit, rollback.rollback, rollback.writer_poisoned),
            (None, Some(true), Some(false))
        );
        assert_eq!(
            conn.read("SELECT count(*) FROM committed_example")?,
            vec![vec![json!(0)]]
        );

        let mut failed = TransactionTrace::default();
        assert!(conn.finish_observed::<()>(Ok(()), &mut failed).is_err());
        assert_eq!(
            (failed.commit, failed.rollback, failed.writer_poisoned),
            (Some(false), Some(false), Some(true))
        );
        assert!(conn.exec("SELECT 1").is_err());
        let mut skipped = TransactionTrace::default();
        assert!(conn.finish_observed::<()>(Ok(()), &mut skipped).is_err());
        assert_eq!(
            (skipped.commit, skipped.rollback, skipped.writer_poisoned),
            (None, None, Some(true))
        );
        Ok(())
    }

    #[test]
    fn streamed_retention_matches_ordinary_schema_and_values() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        conn.exec("CREATE SCHEMA workbench_results")?;
        conn.exec("CREATE SCHEMA c115_private")?;
        conn.exec("CREATE TABLE c115_private.owned_results (physical_id VARCHAR)")?;
        conn.exec("CREATE TYPE example_enum AS ENUM ('red', 'blue')")?;
        let id = "1234567890abcdef1234567890abcdef";
        let sql = r#"SELECT 1 AS a, 2 AS A, 3 AS a_1,
            4 AS __workbench_snapshot_1234567890abcdef1234567890abcdef,
            NULL::DECIMAL(12,2) AS dec, [1, NULL]::INTEGER[] AS l,
            {'field': 'red'::VARCHAR, 'other': NULL::VARCHAR} AS s, NULL AS n; -- original SQL"#;
        let (expected_columns, expected_count) = conn.retain(sql, id, None)?;
        let table = format!("workbench_results.query_{id}");
        let expected_schema = conn.read(&format!("DESCRIBE {table}"))?;
        let expected_values = conn.read_workbench(&format!("SELECT * FROM {table}"), &[])?;
        conn.transaction(|| conn.remove_retained(id))?;
        let (actual_columns, actual_count) = conn.retain_streamed(&db, sql, id, None)?;
        assert_eq!(
            (actual_columns, actual_count),
            (expected_columns, expected_count)
        );
        assert_eq!(conn.read(&format!("DESCRIBE {table}"))?, expected_schema);
        assert_eq!(
            conn.read_workbench(&format!("SELECT * FROM {table}"), &[])?,
            expected_values
        );
        Ok(())
    }

    #[test]
    fn streamed_retention_preserves_nested_enum_schema() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        conn.exec("CREATE SCHEMA workbench_results")?;
        conn.exec("CREATE SCHEMA c115_private")?;
        conn.exec("CREATE TABLE c115_private.owned_results (physical_id VARCHAR)")?;
        conn.exec("CREATE TYPE example_enum AS ENUM ('red', 'blue')")?;
        let id = "1234567890abcdef1234567890abcdef";
        let sql = "SELECT {'field': 'red'::example_enum} AS s";
        let expected = conn.retain(sql, id, None)?;
        let table = format!("workbench_results.query_{id}");
        let expected_schema = conn.read(&format!("DESCRIBE {table}"))?;
        conn.transaction(|| conn.remove_retained(id))?;
        let actual = conn.retain_streamed(&db, sql, id, None)?;
        assert_eq!(actual, expected);
        assert_eq!(conn.read(&format!("DESCRIBE {table}"))?, expected_schema);
        assert_eq!(
            conn.read(&format!("SELECT s.field::VARCHAR FROM {table}"))?,
            vec![vec![json!("red")]]
        );
        Ok(())
    }

    #[test]
    fn diagnose_native_appender_large_transaction_visibility() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let reader = db.connect()?;
        let writer = db.connect()?;
        writer.exec("BEGIN TRANSACTION")?;
        writer.exec("CREATE TABLE probe(n BIGINT, payload VARCHAR)")?;
        reader.exec("BEGIN TRANSACTION READ ONLY")?;
        let stmt = reader.prepare(
            "SELECT i AS n, repeat('x', 1024) AS payload FROM range(131072) t(i)",
            &[1],
        )?;
        let mut result = ResultSet(unsafe { std::mem::zeroed() });
        assert_eq!(
            unsafe { d::duckdb_execute_prepared_streaming(stmt.0, &mut result.0) },
            0
        );
        let mut app = std::ptr::null_mut();
        assert_eq!(
            unsafe {
                d::duckdb_appender_create(
                    writer.0,
                    std::ptr::null(),
                    c("probe")?.as_ptr(),
                    &mut app,
                )
            },
            0
        );
        let mut appended = 0;
        loop {
            let mut chunk = unsafe { d::duckdb_fetch_chunk(result.0) };
            if chunk.is_null() {
                break;
            }
            let count = unsafe { d::duckdb_data_chunk_get_size(chunk) };
            if count == 0 {
                unsafe { d::duckdb_destroy_data_chunk(&mut chunk) };
                break;
            }
            assert_eq!(unsafe { d::duckdb_append_data_chunk(app, chunk) }, 0);
            appended += count;
            unsafe { d::duckdb_destroy_data_chunk(&mut chunk) };
        }
        assert!(unsafe { d::duckdb_result_error(&mut result.0) }.is_null());
        assert_eq!(unsafe { d::duckdb_appender_close(app) }, 0);
        assert_eq!(unsafe { d::duckdb_appender_destroy(&mut app) }, 0);
        drop(result);
        drop(stmt);
        reader.exec("COMMIT")?;
        let before = writer.read_in_transaction(
            "SELECT count(*), count(*) FILTER (WHERE n IS NOT NULL) FROM probe",
        )?;
        let first = writer.read_in_transaction("SELECT n, length(payload) FROM probe LIMIT 1")?;
        writer.exec("COMMIT")?;
        let after =
            reader.read("SELECT count(*), count(*) FILTER (WHERE n IS NOT NULL) FROM probe")?;
        let after_first = reader.read("SELECT n, length(payload) FROM probe LIMIT 1")?;
        eprintln!(
            "appended={appended} before={before:?} before_first={first:?} after={after:?} after_first={after_first:?}"
        );
        assert_eq!(appended, 131072);
        assert_eq!(before, vec![vec![json!(131072), json!(131072)]]);
        assert_eq!(after, before);
        Ok(())
    }

    #[test]
    fn refresh_reads_staged_predecessor_and_commits_atomically() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let writer = db.connect()?;
        let reader = db.connect()?;
        writer.exec("CREATE SCHEMA workbench_results")?;
        writer.exec("CREATE SCHEMA c115_private")?;
        writer.exec("CREATE TABLE c115_private.owned_results (physical_id VARCHAR)")?;
        writer.exec("CREATE TABLE source_values(n INTEGER)")?;
        writer.exec("INSERT INTO source_values VALUES (1)")?;
        let first = "11111111111111111111111111111111";
        let second = "22222222222222222222222222222222";
        writer.retain_streamed(&db, "SELECT n FROM source_values", first, None)?;
        let dependent = format!("SELECT n * 2 AS n FROM workbench_results.query_{first}");
        writer.retain_streamed(&db, &dependent, second, None)?;
        writer.begin()?;
        writer.exec("UPDATE source_values SET n = 7")?;
        writer.refresh_retained("SELECT n FROM source_values", first, None)?;
        writer.refresh_retained(&dependent, second, None)?;
        let query = |id: &str| format!("SELECT n FROM workbench_results.query_{id}");
        assert_eq!(
            writer.read_in_transaction(&query(first))?,
            vec![vec![json!(7)]]
        );
        assert_eq!(
            writer.read_in_transaction(&query(second))?,
            vec![vec![json!(14)]]
        );
        assert_eq!(reader.read(&query(first))?, vec![vec![json!(1)]]);
        assert_eq!(reader.read(&query(second))?, vec![vec![json!(2)]]);
        writer.exec("COMMIT")?;
        assert_eq!(reader.read(&query(first))?, vec![vec![json!(7)]]);
        assert_eq!(reader.read(&query(second))?, vec![vec![json!(14)]]);
        Ok(())
    }

    #[test]
    fn large_retained_full_and_preview_match_baseline() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        conn.exec("CREATE SCHEMA workbench_results")?;
        conn.exec("CREATE SCHEMA c115_private")?;
        conn.exec("CREATE TABLE c115_private.owned_results (physical_id VARCHAR)")?;
        let id = "1234567890abcdef1234567890abcdef";
        let table = format!("workbench_results.query_{id}");
        let sql = "SELECT i AS n, repeat('x', 1024) AS payload FROM range(131072) t(i);";
        for preview in [None, Some(2000)] {
            let baseline = conn.retain(sql, id, preview)?;
            let expected = conn.read(&format!(
                "SELECT count(*), min(n), max(n), sum(length(payload)) FROM {table}"
            ))?;
            conn.transaction(|| conn.remove_retained(id))?;
            let streamed = conn.retain_streamed(&db, sql, id, preview)?;
            assert_eq!(streamed, baseline);
            assert_eq!(
                conn.read(&format!(
                    "SELECT count(*), min(n), max(n), sum(length(payload)) FROM {table}"
                ))?,
                expected
            );
            assert_eq!(conn.read(&format!("SELECT count(*) FROM (SELECT n, row_number() OVER (ORDER BY __workbench_snapshot_{id}) - 1 AS expected FROM {table}) WHERE n <> expected"))?, vec![vec![json!(0)]]);
            conn.transaction(|| conn.remove_retained(id))?;
        }
        Ok(())
    }

    #[test]
    fn streamed_empty_nested_type_matrix_matches_baseline() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        conn.exec("CREATE SCHEMA workbench_results")?;
        conn.exec("CREATE SCHEMA c115_private")?;
        conn.exec("CREATE TABLE c115_private.owned_results (physical_id VARCHAR)")?;
        let id = "1234567890abcdef1234567890abcdef";
        for sql in [
            "SELECT []::UNION(a INTEGER,b VARCHAR)[] AS value WHERE FALSE",
            "SELECT []::UUID[] AS value WHERE FALSE",
            "SELECT []::VARIANT[] AS value WHERE FALSE",
            "SELECT []::GEOMETRY[] AS value WHERE FALSE",
            "SELECT []::TIMESTAMP_NS[] AS value WHERE FALSE",
            "SELECT []::BIGNUM[] AS value WHERE FALSE",
        ] {
            let baseline = match conn.retain(sql, id, None) {
                Ok(value) => value,
                Err(error) => {
                    println!("baseline refused {sql}: {error}");
                    continue;
                }
            };
            let table = format!("workbench_results.query_{id}");
            let schema = conn.read(&format!("DESCRIBE {table}"))?;
            conn.transaction(|| conn.remove_retained(id))?;
            let streamed = conn
                .retain_streamed(&db, sql, id, None)
                .map_err(|error| format!("baseline accepted {sql}; streamed refusal: {error}"))?;
            assert_eq!(baseline, streamed, "{sql}");
            assert_eq!(schema, conn.read(&format!("DESCRIBE {table}"))?, "{sql}");
            conn.transaction(|| conn.remove_retained(id))?;
            println!("matched {sql}");
        }
        Ok(())
    }

    #[test]
    fn streamed_retention_full_and_preview_keep_order() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        conn.exec("CREATE SCHEMA workbench_results")?;
        conn.exec("CREATE SCHEMA c115_private")?;
        conn.exec("CREATE TABLE c115_private.owned_results (physical_id VARCHAR)")?;
        let id = "1234567890abcdef1234567890abcdef";
        for preview in [None, Some(2500)] {
            let (_, count) =
                conn.retain_streamed(&db, "SELECT i AS n FROM range(10000) t(i);", id, preview)?;
            assert_eq!(count, preview.unwrap_or(10000));
            assert_eq!(conn.read(&format!("SELECT count(*) FROM (SELECT n, row_number() OVER (ORDER BY __workbench_snapshot_{id}) - 1 AS expected FROM workbench_results.query_{id}) WHERE n <> expected"))?, vec![vec![json!(0)]]);
            conn.transaction(|| conn.remove_retained(id))?;
        }
        Ok(())
    }

    #[test]
    fn retained_run_accepts_original_terminal_semicolon() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        conn.exec("CREATE SCHEMA workbench_results")?;
        conn.exec("CREATE SCHEMA c115_private")?;
        conn.exec("CREATE TABLE c115_private.owned_results (physical_id VARCHAR)")?;
        let id = "1234567890abcdef1234567890abcdef";
        let (columns, count) = conn.retain_streamed(&db, "SELECT 42 AS answer;", id, None)?;
        assert_eq!(count, 1);
        assert_eq!(columns.len(), 1);
        assert_eq!(
            conn.read(&format!("SELECT answer FROM workbench_results.query_{id}"))?,
            vec![vec![json!(42)]]
        );
        Ok(())
    }

    #[test]
    fn zero_row_wrapper_rejects_accepted_terminal_semicolon() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        conn.exec("BEGIN TRANSACTION READ ONLY")?;
        let sql = "SELECT 42 AS answer;";
        conn.prepare(sql, &[1])?;
        conn.exec(&format!("CREATE TEMP TABLE accepted AS {sql}"))?;
        assert!(
            conn.exec(&format!(
                "CREATE TEMP TABLE wrapped AS SELECT * FROM ({sql}) AS source LIMIT 0"
            ))
            .is_err()
        );
        conn.exec("ROLLBACK")?;
        Ok(())
    }

    #[test]
    fn zero_row_ctas_matches_captured_schema_without_evaluating_rows() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        conn.exec("CREATE TYPE example_enum AS ENUM ('red', 'blue')")?;
        conn.exec("BEGIN TRANSACTION READ ONLY")?;
        let sql = r#"SELECT 1 AS a, 2 AS A, 3 AS a_1,
            4 AS __workbench_snapshot_1234567890abcdef1234567890abcdef,
            NULL::DECIMAL(12,2) AS dec, 'red'::example_enum AS e,
            [1, NULL]::INTEGER[] AS l, {'field': 1, 'other': NULL::VARCHAR} AS s"#;
        conn.prepare(sql, &[1])?;
        conn.exec(&format!("CREATE TEMP TABLE baseline AS {sql}"))?;
        conn.exec(&format!(
            "CREATE TEMP TABLE schema_only AS SELECT * FROM ({sql}) AS source LIMIT 0"
        ))?;
        let expected = conn.read_in_transaction("DESCRIBE baseline")?;
        let actual = conn.read_in_transaction("DESCRIBE schema_only")?;
        assert_eq!(expected, actual);
        let ordinal = "__workbench_snapshot_1234567890abcdef1234567890abcdef";
        conn.exec(&format!("CREATE TEMP TABLE baseline_result AS SELECT row_number() OVER () AS {ordinal}, * FROM baseline"))?;
        conn.exec(&format!("CREATE TEMP TABLE schema_result AS SELECT row_number() OVER () AS {ordinal}, * FROM schema_only"))?;
        assert_eq!(
            conn.read_in_transaction("DESCRIBE baseline_result")?,
            conn.read_in_transaction("DESCRIBE schema_result")?
        );
        let empty_sql = "SELECT CAST(NULL AS INTEGER) AS x WHERE FALSE";
        conn.exec(&format!("CREATE TEMP TABLE empty_baseline AS {empty_sql}"))?;
        conn.exec(&format!(
            "CREATE TEMP TABLE empty_schema AS SELECT * FROM ({empty_sql}) AS source LIMIT 0"
        ))?;
        assert_eq!(
            conn.read_in_transaction("DESCRIBE empty_baseline")?,
            conn.read_in_transaction("DESCRIBE empty_schema")?
        );
        conn.exec("CREATE TEMP TABLE no_eval AS SELECT * FROM (SELECT error('should-not-run')::BIGINT AS x) AS source LIMIT 0")?;
        assert_eq!(
            conn.read_in_transaction("SELECT count(*) FROM no_eval")?,
            vec![vec![json!(0)]]
        );
        conn.exec("ROLLBACK")?;
        Ok(())
    }

    #[test]
    fn preview_reports_failure_after_its_row_cap() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        conn.exec("CREATE SCHEMA workbench_results")?;
        conn.exec("CREATE SCHEMA c115_private")?;
        conn.exec("CREATE TABLE c115_private.owned_results (physical_id VARCHAR)")?;
        let id = "1234567890abcdef1234567890abcdef";
        let sql = "SELECT CASE WHEN i >= 200000 THEN error('late-preview-fault') ELSE i END AS n FROM range(300000) t(i)";
        assert!(conn.retain_streamed(&db, sql, id, Some(2500)).is_err());
        let rows = conn.read("SELECT count(*) FROM information_schema.tables WHERE table_schema = 'workbench_results'")?;
        assert_eq!(rows, vec![vec![json!(0)]]);
        assert_eq!(
            conn.read("SELECT count(*) FROM c115_private.owned_results")?,
            vec![vec![json!(0)]]
        );
        Ok(())
    }

    #[test]
    fn private_scan_keeps_public_result_budget() -> Result<()> {
        let db = Database::open(":memory:", "")?;
        let conn = db.connect()?;
        let sql = "SELECT i, repeat('x', 1024 * 1024) FROM range(9) t(i)";
        assert_eq!(
            conn.read(sql).unwrap_err().to_string(),
            "read result exceeds limit"
        );
        conn.transaction(|| {
            let mut seen = 0;
            conn.scan_in_transaction(sql, &[], |row| {
                assert_eq!(row[0], json!(seen));
                assert_eq!(row[1].as_str().unwrap().len(), 1024 * 1024);
                seen += 1;
                Ok(())
            })?;
            assert_eq!(seen, 9);
            Ok(())
        })
    }
}
