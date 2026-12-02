use crate::{State, database::Connection};
use serde::Deserialize;
use serde_json::{Value, json};
use std::time::{Duration, Instant};
use uuid::Uuid;

#[derive(Clone)]
pub struct Retained {
    columns: Vec<Value>,
    row_count: u64,
    created: Instant,
    physical_id: String,
    sql: String,
    preview: Option<u64>,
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
    grid: Option<Value>,
    #[serde(default = "default_delivery")]
    result_delivery: String,
    #[serde(default = "default_format")]
    result_format: String,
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
    (1..=1000).contains(&size) && delivery == "inline" && matches!(format, "json_matrix" | "toon")
}
fn fail(code: &str, message: &str) -> Value {
    json!({"error":{"code":code,"message":message}})
}
fn valid_id(id: &str) -> bool {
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
) -> Result<Value, ()> {
    if !valid_id(id) {
        return Err(());
    }
    let physical = &result.physical_id;
    let ordinal = format!("__workbench_snapshot_{physical}");
    let sql = format!(
        "SELECT * EXCLUDE ({ordinal}) FROM workbench_results.query_{physical} ORDER BY {ordinal} LIMIT {size} OFFSET {offset}"
    );
    let mut rows = connection.read(&sql).map_err(|_| ())?;
    for row in &mut rows {
        for value in row {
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
    let has_more = offset.saturating_add(rows.len() as u64) < result.row_count;
    Ok(
        json!({"query_id":id,"columns":result.columns,"rows":rows,"row_count":result.row_count,
        "source_row_count":result.row_count,"column_count":result.columns.len(),"offset":offset,"page_size":size,"has_more":has_more}),
    )
}
fn reader(state: &State) -> std::sync::LockResult<std::sync::MutexGuard<'_, Connection>> {
    let idx = state
        .next
        .fetch_add(1, std::sync::atomic::Ordering::Relaxed)
        % state.readers.len();
    state.readers[idx].lock()
}
fn drop_expired(state: &State, conn: &Connection) -> Result<(), ()> {
    let mut registry = state.results.lock().map_err(|_| ())?;
    let expired: Vec<_> = registry
        .iter()
        .filter(|(_, r)| r.created.elapsed() >= Duration::from_secs(3600))
        .map(|(id, _)| id.clone())
        .collect();
    for id in expired {
        let physical = &registry[&id].physical_id;
        conn.exec(&format!(
            "DROP TABLE IF EXISTS workbench_results.query_{physical}"
        ))
        .map_err(|_| ())?;
        registry.remove(&id);
    }
    Ok(())
}

pub fn operation(state: &State, body: &[u8]) -> Value {
    let Ok(env) = serde_json::from_slice::<Envelope>(body) else {
        return fail("value_error", "Invalid request envelope");
    };
    if env.instance_id != state.instance {
        return fail("value_error", "Invalid Project binding");
    }
    match env.operation.as_str() {
        "run" => {
            let Ok(options) = serde_json::from_value::<RunOptions>(env.kwargs) else {
                return fail("value_error", "Invalid Run options");
            };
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
            ) || options.cursor_position.is_some()
                || options.save
                || options.name.is_some()
            {
                return fail("value_error", "Run option is not supported by this Beta");
            }
            let Ok(_capture) = state.publication.read() else {
                return fail(
                    "workbench_unavailable",
                    "Workbench unavailable; restart required",
                );
            };
            let id = Uuid::new_v4().simple().to_string();
            let created = Instant::now();
            let Ok(conn) = reader(state) else {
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
            let Ok((columns, row_count)) = conn.retain(sql, &id, options.preview) else {
                let _ = state
                    .log_tx
                    .try_send((sql.to_owned(), "failed".into(), None, None));
                return fail("query_error", "query failed during execution");
            };
            let result = Retained {
                columns,
                row_count,
                created,
                physical_id: id.clone(),
                sql: sql.to_owned(),
                preview: options.preview,
            };
            let page = result_page(&conn, &id, &result, 0, options.page_size);
            if page.is_err() {
                let _ = conn.exec(&format!("DROP TABLE workbench_results.query_{id}"));
                return fail("query_error", "query result delivery failed");
            }
            if let Ok(mut registry) = state.results.lock() {
                registry.insert(id, result.clone());
            } else {
                let _ = conn.exec(&format!("DROP TABLE workbench_results.query_{id}"));
                return fail(
                    "workbench_unavailable",
                    "Workbench unavailable; restart required",
                );
            }
            let _ = state.log_tx.try_send((
                sql.to_owned(),
                "success".into(),
                Some(row_count),
                Some(result.columns.len() as u64),
            ));
            json!({"result":page.unwrap()})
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
            if options.cursor_position.is_some() {
                return fail("value_error", "Check option is not supported by this Beta");
            }
            let id = Uuid::new_v4().simple().to_string();
            let Ok(conn) = reader(state) else {
                return fail(
                    "workbench_unavailable",
                    "Workbench unavailable; restart required",
                );
            };
            let Ok((columns, row_count)) = conn.retain(sql, &id, None) else {
                return fail("query_error", "query failed during execution");
            };
            if conn
                .exec(&format!("DROP TABLE workbench_results.query_{id}"))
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
            ) || options.grid.is_some()
            {
                return fail("value_error", "Page option is not supported by this Beta");
            }
            if env.args.len() != 2 {
                return fail("value_error", "Invalid Page arguments");
            }
            let (Some(id), Some(offset)) = (env.args[0].as_str(), env.args[1].as_u64()) else {
                return fail("value_error", "Invalid Page arguments");
            };
            let Ok(conn) = reader(state) else {
                return fail(
                    "workbench_unavailable",
                    "Workbench unavailable; restart required",
                );
            };
            if let Ok(_capture) = state.publication.try_read()
                && drop_expired(state, &conn).is_err()
            {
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
            let Some(result) = registry
                .get(id)
                .filter(|r| r.created.elapsed() < Duration::from_secs(3600))
            else {
                return fail("value_error", "unknown query_id");
            };
            let size = options
                .preview
                .map_or(options.page_size, |n| n.min(options.page_size));
            match result_page(&conn, id, result, offset, size) {
                Ok(page) => json!({"result":page}),
                Err(_) => fail("query_error", "query result delivery failed"),
            }
        }
        _ => fail("value_error", "Operation is not supported by this Beta"),
    }
}

// "all" refreshes every retained Result in dependency creation order.
pub fn stage_refresh(
    state: &State,
    conn: &Connection,
) -> crate::database::Result<Vec<(String, String, Retained)>> {
    let mut retained: Vec<_> = state
        .results
        .lock()
        .map_err(|_| "Result registry unavailable")?
        .iter()
        .filter(|(_, r)| r.created.elapsed() < Duration::from_secs(3600))
        .map(|(id, result)| (id.clone(), result.clone()))
        .collect();
    retained.sort_by_key(|(_, result)| result.created);
    retained
        .into_iter()
        .map(|(old, mut result)| {
            (result.columns, result.row_count) =
                conn.refresh_retained(&result.sql, &result.physical_id, result.preview)?;
            Ok((old, Uuid::new_v4().simple().to_string(), result))
        })
        .collect()
}
