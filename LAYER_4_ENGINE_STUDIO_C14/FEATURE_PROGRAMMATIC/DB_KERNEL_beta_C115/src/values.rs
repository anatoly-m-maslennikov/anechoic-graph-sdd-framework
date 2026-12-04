use libduckdb_sys as d;
use serde_json::Value;
use std::ffi::CStr;

type Error = Box<dyn std::error::Error + Send + Sync>;
type Result<T> = std::result::Result<T, Error>;
fn invalid() -> Error {
    "unsupported structured SQL parameter".into()
}
struct Logical(d::duckdb_logical_type);
impl Drop for Logical {
    fn drop(&mut self) {
        unsafe { d::duckdb_destroy_logical_type(&mut self.0) }
    }
}
struct DuckValue(d::duckdb_value);
impl Drop for DuckValue {
    fn drop(&mut self) {
        unsafe { d::duckdb_destroy_value(&mut self.0) }
    }
}
fn wrap(raw: d::duckdb_value) -> Result<DuckValue> {
    if raw.is_null() {
        Err(invalid())
    } else {
        Ok(DuckValue(raw))
    }
}
fn binary(value: &Value) -> Result<Vec<u8>> {
    let hex = value
        .as_object()
        .filter(|fields| fields.len() == 1)
        .and_then(|fields| fields.get("$binary"))
        .and_then(Value::as_str)
        .ok_or_else(invalid)?;
    if !hex.is_ascii() || hex.len() % 2 != 0 {
        return Err(invalid());
    }
    hex.as_bytes()
        .chunks_exact(2)
        .map(|pair| Ok(u8::from_str_radix(std::str::from_utf8(pair)?, 16)?))
        .collect()
}

fn list_value(items: &[Value], child: &Logical) -> Result<DuckValue> {
    if child.0.is_null() {
        return Err(invalid());
    }
    let values = items
        .iter()
        .map(|item| typed(item, child))
        .collect::<Result<Vec<_>>>()?;
    let mut pointers: Vec<_> = values.iter().map(|value| value.0).collect();
    wrap(unsafe {
        d::duckdb_create_list_value(child.0, pointers.as_mut_ptr(), pointers.len() as u64)
    })
}

fn untyped_list(items: &[Value]) -> Result<DuckValue> {
    let matching = |test: fn(&Value) -> bool| items.iter().all(|item| item.is_null() || test(item));
    let element_type = if matching(Value::is_string) {
        d::duckdb_type_DUCKDB_TYPE_VARCHAR
    } else if matching(Value::is_boolean) {
        d::duckdb_type_DUCKDB_TYPE_BOOLEAN
    } else if matching(Value::is_i64) {
        d::duckdb_type_DUCKDB_TYPE_BIGINT
    } else if matching(Value::is_u64) {
        d::duckdb_type_DUCKDB_TYPE_UBIGINT
    } else if matching(Value::is_f64) {
        d::duckdb_type_DUCKDB_TYPE_DOUBLE
    } else {
        return Err(invalid());
    };
    let child = Logical(unsafe { d::duckdb_create_logical_type(element_type) });
    list_value(items, &child)
}

fn timestamp(value: &Value, zoned: bool) -> Result<DuckValue> {
    let key = if zoned { "$timestamptz" } else { "$timestamp" };
    let micros = value
        .as_object()
        .filter(|fields| fields.len() == 1)
        .and_then(|fields| fields.get(key))
        .and_then(Value::as_i64)
        .ok_or_else(invalid)?;
    let native = d::duckdb_timestamp { micros };
    wrap(unsafe {
        if zoned {
            d::duckdb_create_timestamp_tz(native)
        } else {
            d::duckdb_create_timestamp(native)
        }
    })
}

fn typed(value: &Value, kind: &Logical) -> Result<DuckValue> {
    unsafe {
        if value.is_null() {
            return wrap(d::duckdb_create_null_value());
        }
        let raw = match d::duckdb_get_type_id(kind.0) {
            1 => d::duckdb_create_bool(value.as_bool().ok_or_else(invalid)?),
            2 => d::duckdb_create_int8(value.as_i64().ok_or_else(invalid)?.try_into()?),
            3 => d::duckdb_create_int16(value.as_i64().ok_or_else(invalid)?.try_into()?),
            4 => d::duckdb_create_int32(value.as_i64().ok_or_else(invalid)?.try_into()?),
            5 => d::duckdb_create_int64(value.as_i64().ok_or_else(invalid)?),
            6 => d::duckdb_create_uint8(value.as_u64().ok_or_else(invalid)?.try_into()?),
            7 => d::duckdb_create_uint16(value.as_u64().ok_or_else(invalid)?.try_into()?),
            8 => d::duckdb_create_uint32(value.as_u64().ok_or_else(invalid)?.try_into()?),
            9 => d::duckdb_create_uint64(value.as_u64().ok_or_else(invalid)?),
            10 => d::duckdb_create_float(value.as_f64().ok_or_else(invalid)? as f32),
            11 => d::duckdb_create_double(value.as_f64().ok_or_else(invalid)?),
            17 => {
                let s = value.as_str().ok_or_else(invalid)?;
                d::duckdb_create_varchar_length(s.as_ptr().cast(), s.len() as u64)
            }
            18 => {
                let bytes = binary(value)?;
                d::duckdb_create_blob(bytes.as_ptr(), bytes.len() as u64)
            }
            12 => return timestamp(value, false),
            31 => return timestamp(value, true),
            24 => {
                let items = value.as_array().ok_or_else(invalid)?;
                let child = Logical(d::duckdb_list_type_child_type(kind.0));
                return list_value(items, &child);
            }
            25 => {
                let fields = value.as_object().ok_or_else(invalid)?;
                let count = d::duckdb_struct_type_child_count(kind.0);
                if fields.len() != count as usize {
                    return Err(invalid());
                }
                let mut values = Vec::new();
                for i in 0..count {
                    let name = d::duckdb_struct_type_child_name(kind.0, i);
                    if name.is_null() {
                        return Err(invalid());
                    }
                    let key = CStr::from_ptr(name).to_str().map(str::to_owned);
                    d::duckdb_free(name.cast());
                    let key = key?;
                    let child = Logical(d::duckdb_struct_type_child_type(kind.0, i));
                    if child.0.is_null() {
                        return Err(invalid());
                    }
                    values.push(typed(fields.get(&key).ok_or_else(invalid)?, &child)?);
                }
                let mut pointers: Vec<_> = values.iter().map(|v| v.0).collect();
                d::duckdb_create_struct_value(kind.0, pointers.as_mut_ptr())
            }
            _ => return Err(invalid()),
        };
        wrap(raw)
    }
}
pub fn bind_structured(
    stmt: d::duckdb_prepared_statement,
    index: u64,
    value: &Value,
) -> Result<()> {
    unsafe {
        let kind = Logical(d::duckdb_param_logical_type(stmt, index));
        if kind.0.is_null() {
            return Err(invalid());
        }
        let value = if d::duckdb_get_type_id(kind.0) == 0 {
            if let Some(items) = value.as_array() {
                untyped_list(items)?
            } else if value.get("$binary").is_some() {
                let bytes = binary(value)?;
                wrap(d::duckdb_create_blob(bytes.as_ptr(), bytes.len() as u64))?
            } else if value.get("$timestamptz").is_some() {
                timestamp(value, true)?
            } else if value.get("$timestamp").is_some() {
                timestamp(value, false)?
            } else {
                return Err(invalid());
            }
        } else {
            typed(value, &kind)?
        };
        if d::duckdb_bind_value(stmt, index, value.0) != 0 {
            return Err(invalid());
        }
        Ok(())
    }
}
