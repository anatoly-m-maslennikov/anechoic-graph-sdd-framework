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

    pub fn finish<T>(&self, result: Result<T>) -> Result<T> {
        match result {
            Ok(value) => {
                if self.exec("COMMIT").is_err() {
                    let _ = self.rollback();
                    return Err(error());
                }
                Ok(value)
            }
            Err(e) => {
                if self.exec("ROLLBACK").is_err() {
                    self.1.set(false);
                    return Err(error());
                }
                Err(e)
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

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
