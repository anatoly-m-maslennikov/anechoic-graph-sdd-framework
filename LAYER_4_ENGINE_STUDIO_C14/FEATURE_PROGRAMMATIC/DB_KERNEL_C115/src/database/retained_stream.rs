use super::{Connection, Database, Result, ResultSet, c, d, error, native_error};
use serde_json::{Value, json};
use std::{ffi::CStr, ptr};

struct Logical(d::duckdb_logical_type);
impl Drop for Logical {
    fn drop(&mut self) {
        unsafe { d::duckdb_destroy_logical_type(&mut self.0) }
    }
}
struct Chunk(d::duckdb_data_chunk);
impl Drop for Chunk {
    fn drop(&mut self) {
        unsafe { d::duckdb_destroy_data_chunk(&mut self.0) }
    }
}
struct Appender(d::duckdb_appender);
impl Drop for Appender {
    fn drop(&mut self) {
        if !self.0.is_null() {
            unsafe {
                d::duckdb_appender_destroy(&mut self.0);
            }
        }
    }
}
fn identifier(s: &str) -> String {
    format!("\"{}\"", s.replace('"', "\"\""))
}
fn string(s: &str) -> String {
    format!("'{}'", s.replace('\'', "''"))
}
unsafe fn owned_string(ptr: *mut std::ffi::c_char) -> Result<String> {
    if ptr.is_null() {
        return Err(error());
    }
    let value = unsafe { CStr::from_ptr(ptr).to_str().map(str::to_owned) };
    unsafe {
        d::duckdb_free(ptr.cast());
    }
    Ok(value?)
}
// Render types from native logical-type objects, never from user SQL or display text.
unsafe fn type_sql(ty: d::duckdb_logical_type) -> Result<String> {
    if ty.is_null() {
        return Err(error());
    }
    let child = |raw| -> Result<String> {
        let value = Logical(raw);
        unsafe { type_sql(value.0) }
    };
    let id = unsafe { d::duckdb_get_type_id(ty) };
    let simple = match id {
        1 => Some("BOOLEAN"),
        2 => Some("TINYINT"),
        3 => Some("SMALLINT"),
        4 => Some("INTEGER"),
        5 => Some("BIGINT"),
        6 => Some("UTINYINT"),
        7 => Some("USMALLINT"),
        8 => Some("UINTEGER"),
        9 => Some("UBIGINT"),
        10 => Some("FLOAT"),
        11 => Some("DOUBLE"),
        12 => Some("TIMESTAMP"),
        13 => Some("DATE"),
        14 => Some("TIME"),
        15 => Some("INTERVAL"),
        16 => Some("HUGEINT"),
        17 => Some("VARCHAR"),
        18 => Some("BLOB"),
        20 => Some("TIMESTAMP_S"),
        21 => Some("TIMESTAMP_MS"),
        22 => Some("TIMESTAMP_NS"),
        27 => Some("UUID"),
        29 => Some("BIT"),
        30 => Some("TIME WITH TIME ZONE"),
        31 => Some("TIMESTAMP WITH TIME ZONE"),
        32 => Some("UHUGEINT"),
        35 => Some("BIGNUM"),
        36 => Some("\"NULL\""),
        39 => Some("TIME_NS"),
        40 => Some("GEOMETRY"),
        41 => Some("VARIANT"),
        _ => None,
    };
    if id == 17 {
        let alias = unsafe { d::duckdb_logical_type_get_alias(ty) };
        if !alias.is_null() {
            return Ok(identifier(&unsafe { owned_string(alias)? }));
        }
    }
    if let Some(t) = simple {
        return Ok(t.into());
    }
    unsafe {
        Ok(match id {
            19 => format!(
                "DECIMAL({},{})",
                d::duckdb_decimal_width(ty),
                d::duckdb_decimal_scale(ty)
            ),
            23 => {
                let mut values = Vec::new();
                for i in 0..d::duckdb_enum_dictionary_size(ty) {
                    values.push(string(&owned_string(d::duckdb_enum_dictionary_value(
                        ty,
                        i.into(),
                    ))?));
                }
                format!("ENUM({})", values.join(","))
            }
            24 => format!("{}[]", child(d::duckdb_list_type_child_type(ty))?),
            25 => {
                let mut fields = Vec::new();
                for i in 0..d::duckdb_struct_type_child_count(ty) {
                    fields.push(format!(
                        "{} {}",
                        identifier(&owned_string(d::duckdb_struct_type_child_name(ty, i))?),
                        child(d::duckdb_struct_type_child_type(ty, i))?
                    ));
                }
                format!("STRUCT({})", fields.join(","))
            }
            26 => format!(
                "MAP({}, {})",
                child(d::duckdb_map_type_key_type(ty))?,
                child(d::duckdb_map_type_value_type(ty))?
            ),
            28 => {
                let mut fields = Vec::new();
                for i in 0..d::duckdb_union_type_member_count(ty) {
                    fields.push(format!(
                        "{} {}",
                        identifier(&owned_string(d::duckdb_union_type_member_name(ty, i))?),
                        child(d::duckdb_union_type_member_type(ty, i))?
                    ));
                }
                format!("UNION({})", fields.join(","))
            }
            33 => format!(
                "{}[{}]",
                child(d::duckdb_array_type_child_type(ty))?,
                d::duckdb_array_type_array_size(ty)
            ),
            _ => return Err("unsupported native retained type".into()),
        })
    }
}

impl Connection {
    pub fn retain_streamed(
        &self,
        db: &Database,
        sql: &str,
        id: &str,
        preview: Option<u64>,
    ) -> Result<(Vec<Value>, u64)> {
        if !crate::results::valid_id(id) {
            return Err(error());
        }
        self.exec("BEGIN TRANSACTION READ ONLY")?;
        let mut read_open = true;
        let attempt = (|| {
            let columns = self.columns(sql)?;
            let stmt = self.prepare(sql, &[1])?;
            let count = unsafe { d::duckdb_prepared_statement_column_count(stmt.0) };
            if count as usize != columns.len() {
                return Err(error());
            }
            let mut types = vec![Logical(unsafe { d::duckdb_create_logical_type(5) })];
            for i in 0..count {
                types.push(Logical(unsafe {
                    d::duckdb_prepared_statement_column_logical_type(stmt.0, i)
                }));
            }
            let mut expressions = Vec::new();
            for (i, (name, _)) in columns.iter().enumerate() {
                expressions.push(format!(
                    "CAST(NULL AS {}) AS {}",
                    unsafe { type_sql(types[i + 1].0)? },
                    identifier(name)
                ));
            }
            let table = format!("workbench_results.query_{id}");
            let ordinal = format!("__workbench_snapshot_{id}");
            let writer = db.connect()?;
            writer.begin()?;
            let saved = (|| {
                let planned = writer.columns(&format!("SELECT * FROM (SELECT row_number() OVER () AS {ordinal}, * FROM (SELECT {}) AS captured) AS planned LIMIT 0", expressions.join(",")))?;
                if planned.len() != types.len() {
                    return Err(error());
                }
                let mut definitions = Vec::with_capacity(types.len());
                for (entry, ty) in planned.iter().zip(&types) {
                    definitions.push(format!("{} {}", identifier(&entry.0), unsafe {
                        type_sql(ty.0)?
                    }));
                }
                writer.exec(&format!("CREATE TABLE {table} ({})", definitions.join(",")))?;
                let mut result = ResultSet(unsafe { std::mem::zeroed() });
                if unsafe { d::duckdb_execute_prepared_streaming(stmt.0, &mut result.0) } != 0 {
                    return Err(native_error(unsafe {
                        d::duckdb_result_error(&mut result.0)
                    }));
                }
                let mut raw = ptr::null_mut();
                if unsafe {
                    d::duckdb_appender_create(
                        writer.0,
                        c("workbench_results")?.as_ptr(),
                        c(&format!("query_{id}"))?.as_ptr(),
                        &mut raw,
                    )
                } != 0
                {
                    if !raw.is_null() {
                        unsafe {
                            d::duckdb_appender_destroy(&mut raw);
                        }
                    }
                    return Err(error());
                }
                let mut app = Appender(raw);
                let mut retained = 0u64;
                loop {
                    let chunk = Chunk(unsafe { d::duckdb_fetch_chunk(result.0) });
                    if chunk.0.is_null() {
                        break;
                    }
                    let n = unsafe { d::duckdb_data_chunk_get_size(chunk.0) };
                    if n == 0 {
                        break;
                    }
                    let take = preview.map_or(n, |limit| n.min(limit.saturating_sub(retained)));
                    if take == 0 {
                        continue;
                    }
                    let mut rawtypes: Vec<_> = types.iter().map(|t| t.0).collect();
                    let out = Chunk(unsafe {
                        d::duckdb_create_data_chunk(rawtypes.as_mut_ptr(), count + 1)
                    });
                    if out.0.is_null() {
                        return Err(error());
                    }
                    unsafe {
                        let v = d::duckdb_data_chunk_get_vector(out.0, 0);
                        let data = d::duckdb_vector_get_data(v) as *mut i64;
                        if data.is_null() {
                            return Err(error());
                        }
                        for i in 0..take {
                            *data.add(i as usize) = i64::try_from(retained + i + 1)?;
                        }
                        let selection = d::duckdb_create_selection_vector(take);
                        if selection.is_null() {
                            return Err(error());
                        }
                        let indices = d::duckdb_selection_vector_get_data_ptr(selection);
                        if indices.is_null() {
                            d::duckdb_destroy_selection_vector(selection);
                            return Err(error());
                        }
                        for i in 0..take {
                            *indices.add(i as usize) = i as d::sel_t;
                        }
                        for i in 0..count {
                            d::duckdb_vector_copy_sel(
                                d::duckdb_data_chunk_get_vector(chunk.0, i),
                                d::duckdb_data_chunk_get_vector(out.0, i + 1),
                                selection,
                                take,
                                0,
                                0,
                            );
                        }
                        d::duckdb_destroy_selection_vector(selection);
                        d::duckdb_data_chunk_set_size(out.0, take);
                        if d::duckdb_append_data_chunk(app.0, out.0) != 0 {
                            return Err(error());
                        }
                    }
                    retained += take;
                }
                let message = unsafe { d::duckdb_result_error(&mut result.0) };
                if !message.is_null() {
                    return Err(native_error(message));
                }
                if unsafe { d::duckdb_appender_close(app.0) } != 0 {
                    return Err(error());
                }
                unsafe {
                    d::duckdb_appender_destroy(&mut app.0);
                }
                drop(result);
                drop(stmt);
                self.exec("COMMIT")?;
                read_open = false;
                writer.execute_write(
                    "INSERT INTO c115_private.owned_results VALUES (?)",
                    &[json!(id)],
                )?;
                let metadata = writer.retained_metadata(&table, &columns)?;
                if metadata.1 != retained {
                    return Err("retained row count mismatch".into());
                }
                Ok(metadata)
            })();
            writer.finish(saved)
        })();
        if read_open && self.exec("ROLLBACK").is_err() {
            self.1.set(false);
            return Err(error());
        }
        attempt
    }
}
