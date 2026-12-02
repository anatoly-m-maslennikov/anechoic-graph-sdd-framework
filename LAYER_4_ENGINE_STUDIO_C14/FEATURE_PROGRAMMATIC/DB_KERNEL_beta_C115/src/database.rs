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
        self.exec("BEGIN TRANSACTION READ ONLY")?;
        let result = self.read_in_transaction(sql);
        if self.exec("ROLLBACK").is_err() {
            self.1.set(false);
            return Err(error());
        }
        result
    }
    pub fn read_in_transaction(&self, sql: &str) -> Result<Vec<Vec<Value>>> {
        let stmt = self.prepare(sql, &[1])?;
        let mut result = ResultSet(unsafe { std::mem::zeroed() });
        if unsafe { d::duckdb_execute_prepared(stmt.0, &mut result.0) } != 0 {
            return Err(native_error(unsafe {
                d::duckdb_result_error(&mut result.0)
            }));
        }
        let rows = unsafe { d::duckdb_row_count(&mut result.0) };
        let cols = unsafe { d::duckdb_column_count(&mut result.0) };
        let mut out = Vec::new();
        let mut size = 0usize;
        for row in 0..rows {
            let mut values = Vec::new();
            for col in 0..cols {
                unsafe {
                    let r = &mut result.0;
                    let value = if d::duckdb_value_is_null(r, col, row) {
                        Value::Null
                    } else {
                        match d::duckdb_column_type(r, col) {
                            1 => json!(d::duckdb_value_boolean(r, col, row)),
                            2..=8 => json!(d::duckdb_value_int64(r, col, row)),
                            9 => json!(d::duckdb_value_uint64(r, col, row)),
                            10 | 11 => {
                                let value = d::duckdb_value_double(r, col, row);
                                if !value.is_finite() {
                                    return Err("query result contains NaN or infinity".into());
                                }
                                json!(value)
                            }
                            17 => {
                                let p = d::duckdb_value_varchar(r, col, row);
                                if p.is_null() {
                                    return Err(error());
                                }
                                let s = CStr::from_ptr(p).to_str().map(str::to_owned);
                                d::duckdb_free(p.cast());
                                json!(s?)
                            }
                            _ => return Err("unsupported result type".into()),
                        }
                    };
                    size = size.saturating_add(serde_json::to_vec(&value)?.len() + 1);
                    if size > 8 * 1024 * 1024 - 1024 {
                        return Err("read result exceeds limit".into());
                    }
                    values.push(value);
                }
            }
            out.push(values);
        }
        Ok(out)
    }
    fn columns(&self, sql: &str) -> Result<Vec<(String, &'static str)>> {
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
                17 => "VARCHAR",
                _ => return Err("unsupported result type".into()),
            };
            columns.push((name?, kind));
        }
        Ok(columns)
    }
    pub fn retain(&self, sql: &str, id: &str, preview: Option<u64>) -> Result<(Vec<Value>, u64)> {
        if id.len() != 32
            || !id
                .bytes()
                .all(|c| c.is_ascii_hexdigit() && !c.is_ascii_uppercase())
        {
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
        let saved = self.exec(&format!(
            "CREATE TABLE {table} AS SELECT row_number() OVER () AS {ordinal}, * FROM {temp}{limit}"
        ));
        let cleaned = self.exec(&format!("DROP TABLE {temp}"));
        saved?;
        if cleaned.is_err() {
            let _ = self.exec(&format!("DROP TABLE {table}"));
            return Err(error());
        }
        let metadata = self.retained_metadata(&table, &columns);
        if metadata.is_err() {
            let _ = self.exec(&format!("DROP TABLE {table}"));
        }
        metadata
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
        columns: &[(String, &'static str)],
    ) -> Result<(Vec<Value>, u64)> {
        let stored = self.columns(&format!("SELECT * FROM {table} LIMIT 0"))?;
        if stored.len() != columns.len() + 1 {
            return Err(error());
        }
        let mut expressions = Vec::new();
        for ((name, kind), _) in stored.iter().skip(1).zip(columns) {
            let quoted = format!("\"{}\"", name.replace('"', "\"\""));
            let condition = if *kind == "VARCHAR" {
                format!("{quoted} IS NOT NULL AND {quoted} != ''")
            } else {
                format!("{quoted} IS NOT NULL")
            };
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
        let mut result = ResultSet(unsafe { std::mem::zeroed() });
        if unsafe { d::duckdb_execute_prepared(stmt.0, &mut result.0) } != 0 {
            return Err(native_error(unsafe {
                d::duckdb_result_error(&mut result.0)
            }));
        }
        Ok(())
    }

    pub fn transaction<T>(&self, execute: impl FnOnce() -> Result<T>) -> Result<T> {
        self.begin()?;
        self.finish(execute())
    }

    pub fn begin(&self) -> Result<()> {
        self.exec("BEGIN TRANSACTION")
    }

    pub fn finish<T>(&self, result: Result<T>) -> Result<T> {
        match result {
            Ok(value) => {
                if self.exec("COMMIT").is_err() {
                    if self.exec("ROLLBACK").is_err() {
                        self.1.set(false);
                    }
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
