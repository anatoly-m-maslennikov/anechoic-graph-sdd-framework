use crate::database::Result;
use libduckdb_sys as d;
use serde_json::{Map, Value, json};
use std::ffi::CStr;

enum Layout {
    Scalar(u32),
    Decimal { storage: u32, scale: usize },
    List(Box<Layout>),
    Array(Box<Layout>, u64),
    Struct(Vec<(String, Layout)>),
    Map(Box<Layout>, Box<Layout>),
}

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

impl Layout {
    fn from_type(raw: d::duckdb_logical_type) -> Result<Self> {
        if raw.is_null() {
            return Err("missing native result type".into());
        }
        let logical = Logical(raw);
        let ty = logical.0;
        // These accessors return independent child types and allocated names.
        unsafe {
            Ok(match d::duckdb_get_type_id(ty) {
                19 => Self::Decimal {
                    storage: d::duckdb_decimal_internal_type(ty),
                    scale: d::duckdb_decimal_scale(ty) as usize,
                },
                24 => Self::List(Box::new(Self::from_type(d::duckdb_list_type_child_type(
                    ty,
                ))?)),
                25 => Self::Struct(
                    (0..d::duckdb_struct_type_child_count(ty))
                        .map(|index| {
                            let ptr = d::duckdb_struct_type_child_name(ty, index);
                            if ptr.is_null() {
                                return Err("missing native struct name".into());
                            }
                            let name = CStr::from_ptr(ptr).to_str().map(str::to_owned);
                            d::duckdb_free(ptr.cast());
                            Ok((
                                name?,
                                Self::from_type(d::duckdb_struct_type_child_type(ty, index))?,
                            ))
                        })
                        .collect::<Result<_>>()?,
                ),
                26 => Self::Map(
                    Box::new(Self::from_type(d::duckdb_map_type_key_type(ty))?),
                    Box::new(Self::from_type(d::duckdb_map_type_value_type(ty))?),
                ),
                33 => Self::Array(
                    Box::new(Self::from_type(d::duckdb_array_type_child_type(ty))?),
                    d::duckdb_array_type_array_size(ty),
                ),
                kind => Self::Scalar(kind),
            })
        }
    }

    fn at(&self, vector: d::duckdb_vector, row: u64, workbench: bool) -> Result<Value> {
        // Vectors belong to a live materialized chunk. DuckDB defines each
        // scalar width and the child offsets for the flat result layout.
        unsafe {
            let validity = d::duckdb_vector_get_validity(vector);
            if !validity.is_null() && !d::duckdb_validity_row_is_valid(validity, row) {
                return Ok(Value::Null);
            }
            let data = d::duckdb_vector_get_data(vector);
            macro_rules! get {
                ($kind:ty) => {
                    *data.cast::<$kind>().add(row as usize)
                };
            }
            match self {
                Self::Scalar(kind) => {
                    let value = match kind {
                        1 => json!(get!(u8) != 0),
                        2 => json!(get!(i8)),
                        3 => json!(get!(i16)),
                        4 => json!(get!(i32)),
                        5 => signed(i128::from(get!(i64)), workbench)?,
                        6 => json!(get!(u8)),
                        7 => json!(get!(u16)),
                        8 => json!(get!(u32)),
                        9 => unsigned(u128::from(get!(u64)), workbench)?,
                        10 => float(f64::from(get!(f32)))?,
                        11 => float(get!(f64))?,
                        12 | 20..=22 | 31 if workbench => {
                            let native = get!(i64);
                            if matches!(native, i64::MIN | i64::MAX) {
                                return Err("infinite timestamp is unavailable".into());
                            }
                            let micros = match kind {
                                20 => native
                                    .checked_mul(1_000_000)
                                    .ok_or("timestamp out of range")?,
                                21 => native.checked_mul(1_000).ok_or("timestamp out of range")?,
                                22 => native.div_euclid(1_000),
                                _ => native,
                            };
                            let stamp = d::duckdb_from_timestamp(d::duckdb_timestamp { micros });
                            let suffix = if *kind == 31 { "+00:00" } else { "" };
                            let mut clock = time(stamp.time)?;
                            if *kind == 22 && native.rem_euclid(1_000) != 0 {
                                clock.truncate(8);
                                clock
                                    .push_str(&format!(".{:09}", native.rem_euclid(1_000_000_000)));
                            }
                            json!(format!("{}T{}{suffix}", date(stamp.date)?, clock))
                        }
                        13 if workbench => {
                            let value = get!(d::duckdb_date);
                            if !d::duckdb_is_finite_date(value) {
                                return Err("infinite date is unavailable".into());
                            }
                            json!(date(d::duckdb_from_date(value))?)
                        }
                        14 | 39 if workbench => {
                            let native = get!(i64);
                            let micros = if *kind == 39 { native / 1_000 } else { native };
                            json!(time(d::duckdb_from_time(d::duckdb_time { micros }))?)
                        }
                        16 => signed(huge(get!(d::duckdb_hugeint)), workbench)?,
                        17 | 18 => {
                            let mut value = get!(d::duckdb_string_t);
                            let length = d::duckdb_string_t_length(value) as usize;
                            let bytes = if length == 0 {
                                &[]
                            } else {
                                let ptr = d::duckdb_string_t_data(&mut value);
                                std::slice::from_raw_parts(ptr.cast::<u8>(), length)
                            };
                            if *kind == 17 {
                                json!(std::str::from_utf8(bytes)?)
                            } else if workbench {
                                json!(base64(bytes))
                            } else {
                                return Err("unsupported lifecycle result type".into());
                            }
                        }
                        32 => {
                            let value = get!(d::duckdb_uhugeint);
                            unsigned(
                                (u128::from(value.upper) << 64) | u128::from(value.lower),
                                workbench,
                            )?
                        }
                        36 => Value::Null,
                        _ => return Err("unsupported result type".into()),
                    };
                    Ok(value)
                }
                Self::Decimal { storage, scale } if workbench => {
                    let number = match storage {
                        3 => i128::from(get!(i16)),
                        4 => i128::from(get!(i32)),
                        5 => i128::from(get!(i64)),
                        16 => huge(get!(d::duckdb_hugeint)),
                        _ => return Err("unsupported decimal storage".into()),
                    };
                    Ok(json!(decimal(number, *scale)))
                }
                Self::List(child) => {
                    let entry = get!(d::duckdb_list_entry);
                    let values = d::duckdb_list_vector_get_child(vector);
                    child.sequence(values, entry.offset, entry.length, workbench)
                }
                Self::Array(child, width) => child.sequence(
                    d::duckdb_array_vector_get_child(vector),
                    row * width,
                    *width,
                    workbench,
                ),
                Self::Struct(fields) => {
                    let fields = fields
                        .iter()
                        .enumerate()
                        .map(|(index, (name, child))| {
                            Ok((
                                name.clone(),
                                child.at(
                                    d::duckdb_struct_vector_get_child(vector, index as u64),
                                    row,
                                    workbench,
                                )?,
                            ))
                        })
                        .collect::<Result<Map<_, _>>>()?;
                    Ok(Value::Object(fields))
                }
                Self::Map(key, value) => {
                    let entry = get!(d::duckdb_list_entry);
                    // DuckDB gives untyped MAP() NULL key and value types. It
                    // has no keys to convert, but Current returns an object.
                    if entry.length == 0
                        && matches!(key.as_ref(), Self::Scalar(36))
                        && matches!(value.as_ref(), Self::Scalar(36))
                    {
                        return Ok(Value::Object(Map::new()));
                    }
                    if !matches!(key.as_ref(), Self::Scalar(17)) {
                        return Err("result mapping keys must be strings".into());
                    }
                    let pairs = d::duckdb_list_vector_get_child(vector);
                    let keys = d::duckdb_struct_vector_get_child(pairs, 0);
                    let values = d::duckdb_struct_vector_get_child(pairs, 1);
                    let mut object = Map::new();
                    for nth in entry.offset..entry.offset + entry.length {
                        let key = key.at(keys, nth, workbench)?;
                        let key = key.as_str().ok_or("result mapping keys must be strings")?;
                        object.insert(key.to_owned(), value.at(values, nth, workbench)?);
                    }
                    Ok(Value::Object(object))
                }
                _ => Err("unsupported lifecycle result type".into()),
            }
        }
    }

    fn sequence(
        &self,
        vector: d::duckdb_vector,
        offset: u64,
        size: u64,
        workbench: bool,
    ) -> Result<Value> {
        (offset..offset + size)
            .map(|row| self.at(vector, row, workbench))
            .collect::<Result<Vec<_>>>()
            .map(Value::Array)
    }
}

pub fn rows(result: &mut d::duckdb_result, workbench: bool) -> Result<Vec<Vec<Value>>> {
    materialized_rows(result, workbench, Some(8 * 1024 * 1024 - 1024))
}

pub(crate) fn materialized_rows(
    result: &mut d::duckdb_result, workbench: bool, byte_limit: Option<usize>,
) -> Result<Vec<Vec<Value>>> {
    let layout = result_layout(result)?;
    let mut output = Vec::new();
    let mut bytes = 0usize;
    for index in 0..unsafe { d::duckdb_result_chunk_count(*result) } {
        let chunk = Chunk(unsafe { d::duckdb_result_get_chunk(*result, index) });
        if chunk.0.is_null() {
            return Err("native result chunk unavailable".into());
        }
        visit_chunk(&chunk, &layout, workbench, &mut |values| {
            if let Some(limit) = byte_limit {
                for value in &values {
                    bytes = bytes.saturating_add(serde_json::to_vec(value)?.len() + 1);
                    if bytes > limit {
                        return Err("read result exceeds limit".into());
                    }
                }
            }
            output.push(values);
            Ok(())
        })?;
    }
    Ok(output)
}

/// Visit a streaming query once without retaining the complete output.
pub fn stream_rows(
    result: &mut d::duckdb_result,
    workbench: bool,
    mut visit: impl FnMut(Vec<Value>) -> Result<()>,
) -> Result<()> {
    let layout = result_layout(result)?;
    loop {
        let chunk = Chunk(unsafe { d::duckdb_fetch_chunk(*result) });
        if chunk.0.is_null() {
            break;
        }
        visit_chunk(&chunk, &layout, workbench, &mut |row| {
            if serde_json::to_vec(&row)?.len() > 8 * 1024 * 1024 - 1024 {
                return Err("query result row exceeds limit".into());
            }
            visit(row)
        })?;
    }
    let message = unsafe { d::duckdb_result_error(result) };
    if !message.is_null() {
        return Err(unsafe { CStr::from_ptr(message) }
            .to_string_lossy()
            .into_owned()
            .into());
    }
    Ok(())
}

fn result_layout(result: &mut d::duckdb_result) -> Result<Vec<Layout>> {
    unsafe {
        (0..d::duckdb_column_count(result))
            .map(|i| Layout::from_type(d::duckdb_column_logical_type(result, i)))
            .collect()
    }
}

fn visit_chunk(
    chunk: &Chunk,
    layout: &[Layout],
    workbench: bool,
    visit: &mut impl FnMut(Vec<Value>) -> Result<()>,
) -> Result<()> {
    unsafe {
        let vectors: Vec<_> = (0..layout.len())
            .map(|column| d::duckdb_data_chunk_get_vector(chunk.0, column as u64))
            .collect();
        for row in 0..d::duckdb_data_chunk_get_size(chunk.0) {
            let values = layout
                .iter()
                .zip(&vectors)
                .map(|(kind, vector)| kind.at(*vector, row, workbench))
                .collect::<Result<_>>()?;
            visit(values)?;
        }
    }
    Ok(())
}

fn huge(value: d::duckdb_hugeint) -> i128 {
    (i128::from(value.upper) << 64) | i128::from(value.lower)
}

fn signed(value: i128, workbench: bool) -> Result<Value> {
    if workbench && value.unsigned_abs() > 9_007_199_254_740_991 {
        Ok(json!(value.to_string()))
    } else {
        Ok(json!(i64::try_from(value)?))
    }
}

fn unsigned(value: u128, workbench: bool) -> Result<Value> {
    if workbench && value > 9_007_199_254_740_991 {
        Ok(json!(value.to_string()))
    } else {
        Ok(json!(u64::try_from(value)?))
    }
}

fn float(value: f64) -> Result<Value> {
    if value.is_finite() {
        Ok(json!(value))
    } else {
        Err("query result contains NaN or infinity".into())
    }
}

fn date(value: d::duckdb_date_struct) -> Result<String> {
    if !(1..=9999).contains(&value.year) {
        return Err("date is outside Workbench range".into());
    }
    Ok(format!(
        "{:04}-{:02}-{:02}",
        value.year, value.month, value.day
    ))
}

fn time(value: d::duckdb_time_struct) -> Result<String> {
    if !(0..24).contains(&value.hour) {
        return Err("time is outside Workbench range".into());
    }
    let mut result = format!("{:02}:{:02}:{:02}", value.hour, value.min, value.sec);
    if value.micros != 0 {
        result.push_str(&format!(".{:06}", value.micros));
    }
    Ok(result)
}

fn decimal(signed: i128, scale: usize) -> String {
    let number = signed.unsigned_abs();
    let digits = format!("{number:0>width$}", width = scale + 1);
    let mut display = if signed < 0 {
        "-".to_owned()
    } else {
        String::new()
    };
    let point = digits.len() - scale;
    display.push_str(&digits[..point]);
    if scale != 0 {
        display.push('.');
        display.push_str(&digits[point..]);
    }
    display
}
fn base64(bytes: &[u8]) -> String {
    const DIGITS: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    let mut output = String::with_capacity(7 + bytes.len().div_ceil(3) * 4);
    output.push_str("base64:");
    for chunk in bytes.chunks(3) {
        let first = chunk[0];
        let second = chunk.get(1).copied().unwrap_or(0);
        let third = chunk.get(2).copied().unwrap_or(0);
        output.push(DIGITS[(first >> 2) as usize] as char);
        output.push(DIGITS[(((first & 3) << 4) | (second >> 4)) as usize] as char);
        output.push(if chunk.len() > 1 {
            DIGITS[(((second & 15) << 2) | (third >> 6)) as usize] as char
        } else {
            '='
        });
        output.push(if chunk.len() > 2 {
            DIGITS[(third & 63) as usize] as char
        } else {
            '='
        });
    }
    output
}
