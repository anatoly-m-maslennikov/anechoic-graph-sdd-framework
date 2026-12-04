use crate::{State, database::Connection, delivery, grid::Grid};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{
    collections::{BTreeSet, HashMap},
    io::Write,
    time::{Duration, Instant},
};
use uuid::Uuid;

#[derive(Clone)]
pub struct Retained {
    columns: Vec<Value>,
    row_count: u64,
    created: Instant,
    physical_id: String,
    dependencies: BTreeSet<String>,
    pinned: bool,
    released: bool,
}
impl Retained {
    pub fn visible(&self, ttl: Duration) -> bool {
        !self.released && (self.pinned || self.created.elapsed() < ttl)
    }
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Envelope {
    instance_id: String,
    operation: String,
    args: Vec<Value>,
    kwargs: Value,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct RunOptions {
    #[serde(default = "default_size")]
    page_size: u64,
    #[serde(default)]
    cursor_position: Option<u64>,
    #[serde(default)]
    save: bool,
    #[serde(default)]
    preview: Option<u64>,
    #[serde(default)]
    name: Option<String>,
    #[serde(default = "default_delivery")]
    result_delivery: String,
    #[serde(default = "default_format")]
    result_format: String,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct CheckOptions {
    #[serde(default)]
    cursor_position: Option<u64>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct PageOptions {
    #[serde(default = "default_size")]
    page_size: u64,
    #[serde(default)]
    preview: Option<u64>,
    #[serde(default)]
    grid: Option<Grid>,
    #[serde(default = "default_delivery")]
    result_delivery: String,
    #[serde(default = "default_format")]
    result_format: String,
}
pub fn validate_cursor(sql: &str, cursor: Option<u64>) -> Result<(), &'static str> {
    let Some(cursor) = cursor else { return Ok(()) };
    let mut units = 0;
    for ch in sql.chars() {
        if units == cursor {
            return Ok(());
        }
        units += ch.len_utf16() as u64;
        if units > cursor {
            return Err("cursor_position must be a UTF-16 boundary");
        }
    }
    if units == cursor {
        Ok(())
    } else {
        Err("cursor_position is outside SQL")
    }
}

fn workbench_sql<'a>(conn: &Connection, sql: &'a str) -> &'a str {
    if !sql.to_ascii_uppercase().contains("VIEW") || conn.statement_count(sql).unwrap_or(0) != 0 {
        return sql;
    }
    let trimmed = sql.trim_end();
    let statement = trimmed.strip_suffix(';').unwrap_or(trimmed).trim_end();
    let mut suffix = statement.split_whitespace().rev();
    let (Some(last), Some(previous)) = (suffix.next(), suffix.next()) else {
        return sql;
    };
    let last = last.to_ascii_uppercase();
    let previous_upper = previous.to_ascii_uppercase();
    let marker = if matches!(
        last.as_str(),
        "TABLE" | "DOC" | "DOCUMENT" | "STRUCTURE" | "GRAPH" | "IMPORTS"
    ) && previous_upper == "VIEW"
    {
        previous
    } else if matches!(last.as_str(), "VERTICAL" | "HORIZONTAL")
        && matches!(previous_upper.as_str(), "GRAPH" | "IMPORTS")
    {
        let Some(marker) = suffix
            .next()
            .filter(|word| word.eq_ignore_ascii_case("VIEW"))
        else {
            return sql;
        };
        marker
    } else {
        return sql;
    };
    let source = sql[..marker.as_ptr() as usize - sql.as_ptr() as usize].trim_end();
    if conn.statement_count(source).is_ok_and(|count| count == 1) {
        source
    } else {
        sql
    }
}

fn default_size() -> u64 {
    100
}
fn default_delivery() -> String {
    "file".into()
}
fn default_format() -> String {
    "json_matrix".into()
}
fn supported(size: u64, delivery: &str, format: &str) -> bool {
    (1..=1000).contains(&size) && delivery::valid(delivery, format)
}
pub fn fail(code: &str, message: &str) -> Value {
    json!({"error":{"code":code,"message":message}})
}
pub fn valid_id(id: &str) -> bool {
    id.len() == 32
        && id
            .bytes()
            .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase())
}
fn result_page(
    connection: &Connection,
    id: &str,
    result: &Retained,
    offset: u64,
    size: u64,
    grid: &Grid,
) -> Result<Value, ()> {
    if !valid_id(id) {
        return Err(());
    }
    let physical = &result.physical_id;
    let ordinal = format!("__workbench_snapshot_{physical}");
    let sql = format!(
        "SELECT * EXCLUDE ({ordinal}) FROM workbench_results.query_{physical} ORDER BY {ordinal} LIMIT {size} OFFSET {offset}"
    );
    let (mut rows, row_count) = if offset > i64::MAX as u64 {
        if grid.empty() {
            (Vec::new(), result.row_count)
        } else {
            grid.page(connection, physical, i64::MAX as u64, 0)
                .map_err(|_| ())?
        }
    } else if grid.empty() {
        (
            connection.read_workbench(&sql, &[]).map_err(|_| ())?,
            result.row_count,
        )
    } else {
        grid.page(connection, physical, offset, size)
            .map_err(|_| ())?
    };
    let source_width = result.columns.len();
    for row in &mut rows {
        for value in row.iter_mut().take(source_width) {
            if let Some(n) = value.as_i64() {
                if n.unsigned_abs() > 9_007_199_254_740_991 {
                    *value = json!(n.to_string());
                }
            } else if let Some(n) = value.as_u64()
                && n > 9_007_199_254_740_991
            {
                *value = json!(n.to_string());
            }
        }
    }
    let groups = grid.groups(&mut rows);
    let has_more = offset.saturating_add(rows.len() as u64) < row_count;
    let mut page = json!({"query_id":id,"columns":result.columns,"rows":rows,"row_count":row_count,
        "source_row_count":result.row_count,"column_count":source_width,"offset":offset,"page_size":size,"has_more":has_more});
    if let Some(groups) = groups {
        page["groups"] = json!(groups);
    }
    Ok(page)
}
pub fn reader(state: &State) -> std::sync::LockResult<std::sync::MutexGuard<'_, Connection>> {
    let idx = state
        .next
        .fetch_add(1, std::sync::atomic::Ordering::Relaxed)
        % state.readers.len();
    state.readers[idx].lock()
}
fn result_reader(state: &State) -> std::sync::LockResult<std::sync::MutexGuard<'_, Connection>> {
    state.writer.lock()
}
pub fn init(conn: &Connection) -> crate::database::Result<()> {
    conn.exec(
        "CREATE TABLE IF NOT EXISTS c115_private.owned_results (physical_id VARCHAR PRIMARY KEY)",
    )?;
    conn.transaction(|| {
        for row in conn.read_in_transaction("SELECT physical_id FROM c115_private.owned_results")? {
            conn.remove_retained(row[0].as_str().ok_or("Invalid retained Result identity")?)?;
        }
        Ok(())
    })
}

fn retained_ids(registry: &HashMap<String, Retained>, ttl: Duration) -> BTreeSet<String> {
    let by_table: std::collections::BTreeMap<_, _> = registry
        .iter()
        .map(|(id, r)| (format!("query_{}", r.physical_id), id))
        .collect();
    let mut live: BTreeSet<_> = registry
        .iter()
        .filter(|(_, r)| r.visible(ttl))
        .map(|(id, _)| id.clone())
        .collect();
    let mut pending: Vec<_> = live.iter().cloned().collect();
    while let Some(id) = pending.pop() {
        for name in &registry[&id].dependencies {
            if let Some(&dep) = by_table.get(name)
                && live.insert(dep.clone())
            {
                pending.push(dep.clone());
            }
        }
    }
    live
}

fn prune(
    registry: &mut HashMap<String, Retained>,
    conn: &Connection,
    ttl: Duration,
) -> crate::database::Result<()> {
    let live = retained_ids(registry, ttl);
    let expired: Vec<_> = registry
        .keys()
        .filter(|id| !live.contains(*id))
        .cloned()
        .collect();
    if expired.is_empty() {
        return Ok(());
    }
    conn.transaction(|| {
        for id in &expired {
            let physical = &registry[id].physical_id;
            conn.remove_retained(physical)?;
        }
        Ok(())
    })?;
    registry.retain(|id, _| live.contains(id));
    Ok(())
}

fn drop_expired(state: &State, conn: &Connection) -> crate::database::Result<()> {
    let mut registry = state
        .results
        .lock()
        .map_err(|_| "Result registry unavailable")?;
    prune(&mut registry, conn, state.result_ttl)
}

/// Write one response as bounded frames; no query output is retained.
pub fn stream_operation(
    state: &State,
    body: &[u8],
    stream: &mut impl Write,
) -> std::io::Result<()> {
    fn frame(stream: &mut impl Write, value: &Value) -> std::io::Result<()> {
        serde_json::to_writer(&mut *stream, value)?;
        stream.write_all(b"\n")?;
        stream.flush()
    }
    stream.write_all(
        b"HTTP/1.1 200 OK\r\nContent-Type: application/x-ndjson\r\nConnection: close\r\n\r\n",
    )?;
    let parsed = serde_json::from_slice::<Envelope>(body).ok();
    let request = parsed.and_then(|env| {
        if env.instance_id != state.instance || env.operation != "run" || env.args.len() != 1 {
            return None;
        }
        let sql = env.args[0].as_str()?.to_owned();
        let options = serde_json::from_value::<RunOptions>(env.kwargs).ok()?;
        if options.save
            || options.name.is_some()
            || options.result_delivery == "file"
            || options.result_format != "json_matrix"
            || !supported(
                options.page_size,
                &options.result_delivery,
                &options.result_format,
            )
            || validate_cursor(&sql, options.cursor_position).is_err()
        {
            return None;
        }
        Some((sql, options))
    });
    let Some((sql, options)) = request else {
        return frame(
            stream,
            &json!({"type":"error","code":"value_error","message":"Invalid Run request"}),
        );
    };
    let Ok(conn) = reader(state) else {
        return frame(
            stream,
            &json!({"type":"error","code":"workbench_unavailable","message":"Query reader unavailable"}),
        );
    };
    let selected = workbench_sql(&conn, &sql);
    let Ok(columns) = conn.columns(selected) else {
        drop(conn);
        return frame(
            stream,
            &json!({"type":"error","code":"query_error","message":"query failed during execution"}),
        );
    };
    let columns: Vec<_> = columns
        .into_iter()
        .map(|(name, kind)| json!({"name":name,"type":kind}))
        .collect();
    frame(stream, &json!({"type":"columns","columns":columns}))?;
    let mut emitted = 0u64;
    let result = conn.stream_workbench(selected, |row| {
        if options.preview.is_none_or(|limit| emitted < limit) {
            frame(stream, &json!({"type":"row","values":row}))?;
            emitted += 1;
        }
        Ok(())
    });
    drop(conn);
    if let Err(error) = result {
        return match error.downcast::<std::io::Error>() {
            Ok(io) => {
                crate::diagnostic::emit(&json!({
                    "component":"C115", "role":"query", "pid":std::process::id(),
                    "event":"stream_read_settled", "read_transaction":"rolled_back",
                    "delivery":"unknown"
                }));
                Err(*io)
            }
            Err(_) => frame(
                stream,
                &json!({"type":"error","code":"query_error","message":"query failed during execution"}),
            ),
        };
    }
    frame(stream, &json!({"type":"done","row_count":emitted}))
}

pub fn operation(state: &State, body: &[u8]) -> Value {
    let Ok(env) = serde_json::from_slice::<Envelope>(body) else {
        return fail("value_error", "Invalid request envelope");
    };
    if env.instance_id != state.instance {
        return fail("value_error", "Invalid Project binding");
    }
    if matches!(
        env.operation.as_str(),
        "run" | "page" | "pin" | "unpin" | "drop"
    ) {
        return fail(
            "value_error",
            "Query output is available only in the Run stream",
        );
    }
    dispatch(state, env)
}

fn dispatch(state: &State, mut env: Envelope) -> Value {
    let (required, optional): (&[&str], &[&str]) = match env.operation.as_str() {
        "run" => (&["sql"], &["page_size", "cursor_position"]),
        "check" => (&["sql"], &["cursor_position"]),
        "page" => (&["query_id", "offset"], &["page_size"]),
        _ => (&[], &[]),
    };
    let Some(kwargs) = env.kwargs.as_object_mut() else {
        return fail("value_error", "Invalid request envelope");
    };
    if !(required.is_empty() && optional.is_empty()) {
        if env.args.len() > required.len() + optional.len() {
            return fail("value_error", "Invalid request arguments");
        }
        for (position, name) in required.iter().enumerate() {
            if position >= env.args.len() {
                let Some(value) = kwargs.remove(*name) else {
                    return fail("value_error", "Invalid request arguments");
                };
                env.args.push(value);
            } else if kwargs.contains_key(*name) {
                return fail("value_error", "Invalid request arguments");
            }
        }
        for (name, value) in optional.iter().zip(env.args.drain(required.len()..)) {
            if kwargs.insert((*name).to_owned(), value).is_some() {
                return fail("value_error", "Invalid request arguments");
            }
        }
    }
    match env.operation.as_str() {
        "run" => {
            let Ok(options) = serde_json::from_value::<RunOptions>(env.kwargs) else {
                return fail("value_error", "Invalid Run options");
            };
            if options.save || options.name.is_some() {
                return fail("value_error", "Save must be handled by the Workbench owner");
            }
            let Some(sql) = (env.args.len() == 1)
                .then(|| env.args[0].as_str())
                .flatten()
            else {
                return fail("value_error", "Invalid Run SQL");
            };
            if !supported(
                options.page_size,
                &options.result_delivery,
                &options.result_format,
            ) || (!options.save && options.name.is_some())
            {
                return fail("value_error", "Run option is not supported by this Beta");
            }
            if let Err(error) = validate_cursor(sql, options.cursor_position) {
                return fail("value_error", error);
            }
            let id = Uuid::new_v4().simple().to_string();
            let created = Instant::now();
            let Ok(conn) = reader(state) else {
                return fail(
                    "workbench_unavailable",
                    "Workbench unavailable; restart required",
                );
            };
            let result_guard = match state.writer.lock() {
                Ok(guard) => guard,
                Err(_) => return fail("workbench_unavailable", "Result storage unavailable"),
            };
            let result_conn: &Connection = &result_guard;
            let prune = drop_expired(state, result_conn).is_err();
            if prune {
                return fail(
                    "workbench_unavailable",
                    "Result cleanup failed; restart required",
                );
            }
            let response = (|| {
                let selected = workbench_sql(&conn, sql);
                let Ok((columns, row_count)) =
                    conn.retain_streamed(&state._database, selected, &id, options.preview)
                else {
                    return fail("query_error", "query failed during execution");
                };
                let names = conn.table_names(selected);
                let mut dependencies = names.unwrap_or_default();
                dependencies.extend(
                    sql.split(|c: char| !(c.is_ascii_alphanumeric() || c == '_'))
                        .map(str::to_ascii_lowercase)
                        .filter(|word| word.strip_prefix("query_").is_some_and(valid_id)),
                );
                let result = Retained {
                    columns,
                    row_count,
                    created,
                    physical_id: id.clone(),
                    dependencies,
                    pinned: false,
                    released: false,
                };
                let page = result_page(
                    result_conn,
                    &id,
                    &result,
                    0,
                    options.page_size,
                    &Grid::default(),
                );
                if page.is_err() {
                    let _ = result_conn.transaction(|| result_conn.remove_retained(&id));
                    return fail("query_error", "query result delivery failed");
                }
                if let Ok(mut registry) = state.results.lock() {
                    registry.insert(id.clone(), result.clone());
                } else {
                    let _ = result_conn.transaction(|| result_conn.remove_retained(&id));
                    return fail(
                        "workbench_unavailable",
                        "Workbench unavailable; restart required",
                    );
                }
                let page = page.unwrap();
                let read = |offset, size| {
                    result_page(result_conn, &id, &result, offset, size, &Grid::default())
                        .map_err(|_| "query result delivery failed".into())
                };
                json!({"result": delivery::deliver(state.fixture_directory.as_deref(), page,
                &options.result_delivery, &options.result_format, Some(read))})
            })();
            response
        }
        "check" => {
            let Ok(options) = serde_json::from_value::<CheckOptions>(env.kwargs) else {
                return fail("value_error", "Invalid Check options");
            };
            let Some(sql) = (env.args.len() == 1)
                .then(|| env.args[0].as_str())
                .flatten()
            else {
                return fail("value_error", "Invalid Check SQL");
            };
            if let Err(error) = validate_cursor(sql, options.cursor_position) {
                return fail("value_error", error);
            }
            let id = Uuid::new_v4().simple().to_string();
            let Ok(conn) = reader(state) else {
                return fail(
                    "workbench_unavailable",
                    "Workbench unavailable; restart required",
                );
            };
            let selected = workbench_sql(&conn, sql);
            let Ok((columns, row_count)) =
                conn.retain_streamed(&state._database, selected, &id, None)
            else {
                return fail("query_error", "query failed during execution");
            };
            let Ok(result_conn) = result_reader(state) else {
                return fail("workbench_unavailable", "Result storage unavailable");
            };
            if result_conn
                .transaction(|| result_conn.remove_retained(&id))
                .is_err()
            {
                return fail(
                    "workbench_unavailable",
                    "Result cleanup failed; restart required",
                );
            }
            json!({"result": {"valid": true, "column_count": columns.len(), "columns": columns, "row_count": row_count}})
        }
        "page" => {
            let Ok(options) = serde_json::from_value::<PageOptions>(env.kwargs) else {
                return fail("value_error", "Invalid Page options");
            };
            if !supported(
                options.page_size,
                &options.result_delivery,
                &options.result_format,
            ) {
                return fail("value_error", "Page option is not supported by this Beta");
            }
            if env.args.len() != 2 {
                return fail("value_error", "Invalid Page arguments");
            }
            let (Some(id), Some(offset)) = (env.args[0].as_str(), env.args[1].as_u64()) else {
                return fail("value_error", "Invalid Page arguments");
            };
            let Ok(conn) = result_reader(state) else {
                return fail(
                    "workbench_unavailable",
                    "Workbench unavailable; restart required",
                );
            };
            if drop_expired(state, &conn).is_err() {
                return fail(
                    "workbench_unavailable",
                    "Result cleanup failed; restart required",
                );
            }
            let Ok(registry) = state.results.lock() else {
                return fail(
                    "workbench_unavailable",
                    "Workbench unavailable; restart required",
                );
            };
            let Some(result) = registry.get(id).filter(|r| r.visible(state.result_ttl)) else {
                return fail("value_error", "unknown query_id");
            };
            let size = options
                .preview
                .map_or(options.page_size, |n| n.min(options.page_size));
            let grid = options.grid.unwrap_or_default();
            if grid.validate(result.columns.len()).is_err() {
                return fail("value_error", "grid column is out of range");
            }
            match result_page(&conn, id, result, offset, size, &grid) {
                Ok(page) => json!({"result": delivery::deliver(state.fixture_directory.as_deref(),
                    page, &options.result_delivery, &options.result_format,
                    None::<fn(u64, u64) -> crate::database::Result<Value>>)}),
                Err(_) => fail("query_error", "query result delivery failed"),
            }
        }
        "pin" | "unpin" | "drop" => {
            let [argument] = env.args.as_slice() else {
                return fail("value_error", "Invalid Result arguments");
            };
            let Some(id) = argument
                .as_str()
                .filter(|_| env.kwargs.as_object().is_some_and(|v| v.is_empty()))
            else {
                return fail("value_error", "Invalid Result arguments");
            };
            let unavailable = || {
                fail(
                    "workbench_unavailable",
                    "Workbench unavailable; restart required",
                )
            };
            let Ok(conn) = result_reader(state) else {
                return unavailable();
            };
            let Ok(mut registry) = state.results.lock() else {
                return unavailable();
            };
            let Some(result) = registry.get_mut(id).filter(|r| r.visible(state.result_ttl)) else {
                return fail("value_error", "unknown query_id");
            };
            match env.operation.as_str() {
                "pin" => result.pinned = true,
                "unpin" => result.pinned = false,
                _ => {
                    result.released = true;
                    if prune(&mut registry, &conn, state.result_ttl).is_err() {
                        registry
                            .get_mut(id)
                            .expect("rollback retains Result metadata")
                            .released = false;
                        return unavailable();
                    }
                }
            }
            json!({"result":{"changed":true}})
        }
        _ => fail("value_error", "Operation is not supported by this Beta"),
    }
}
