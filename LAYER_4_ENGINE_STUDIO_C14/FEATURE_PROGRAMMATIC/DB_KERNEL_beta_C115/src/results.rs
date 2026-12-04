use crate::{State, database::Connection, delivery, grid::Grid, saved};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{
    collections::{BTreeSet, HashMap},
    time::{Duration, Instant},
};
use uuid::Uuid;

#[derive(Clone)]
pub struct Retained {
    columns: Vec<Value>,
    row_count: u64,
    created: Instant,
    physical_id: String,
    sql: String,
    preview: Option<u64>,
    dependencies: BTreeSet<String>,
    unknown_dependencies: bool,
    pinned: bool,
    released: bool,
}
impl Retained {
    pub fn metadata(&self, id: &str) -> Value {
        json!({"status":"success","error":null,"query_id":id,
            "row_count":self.row_count,"column_count":self.columns.len()})
    }

    pub fn visible(&self, ttl: Duration) -> bool {
        !self.released && (self.pinned || self.created.elapsed() < ttl)
    }
}
pub(crate) const WORKBENCH_DIRECT: &[&str] =
    &["run", "page", "check", "schema", "load", "saved_list"];
pub(crate) const WORKBENCH_INTERFACE: &[&str] = &[
    "query_log_list",
    "query_log_get",
    "workspace_open",
    "workspace_list",
    "workspace_get",
    "view_create",
    "view_duplicate",
    "view_list",
    "view_get",
    "view_update",
    "view_run",
    "view_check",
    "view_fetch",
    "view_focus",
    "view_rename",
    "view_remove",
];
pub(crate) const WORKBENCH_SAVE: &[&str] = &["run_save", "view_run_save", "save_view", "view_save"];

pub(crate) fn selected_grant(body: &[u8], instance: &str) -> Option<String> {
    let env: Envelope = serde_json::from_slice(body).ok()?;
    if env.instance_id != instance {
        return None;
    }
    let kwargs = env.kwargs.as_object()?;
    let save = |value: Option<&Value>| value.map_or(Some(false), Value::as_bool);
    match env.operation.as_str() {
        "run" if save(kwargs.get("save"))? => Some("run_save".into()),
        "interface_call" if kwargs.is_empty() => {
            let [name, args] = env.args.as_slice() else {
                return None;
            };
            let name = name.as_str()?;
            let args = args.as_object()?;
            match name {
                "view_run" if save(args.get("save"))? => Some("view_run_save".into()),
                "view_save" => Some(name.into()),
                _ if WORKBENCH_INTERFACE.contains(&name) => Some(name.into()),
                _ => None,
            }
        }
        "save_view" => Some(env.operation),
        op if WORKBENCH_DIRECT.contains(&op) => Some(env.operation),
        _ => None,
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
    if state.query_only {
        state.writer.lock()
    } else {
        reader(state)
    }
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

pub fn operation(state: &State, body: &[u8]) -> Value {
    let Ok(env) = serde_json::from_slice::<Envelope>(body) else {
        return fail("value_error", "Invalid request envelope");
    };
    if env.instance_id != state.instance {
        return fail("value_error", "Invalid Project binding");
    }
    dispatch(state, env, false)
}

pub fn workspace_query(state: &State, op: &str, args: Vec<Value>, kwargs: Value) -> Value {
    dispatch(
        state,
        Envelope {
            instance_id: state.instance.clone(),
            operation: op.to_owned(),
            args,
            kwargs,
        },
        op == "run",
    )
}

fn dispatch(state: &State, mut env: Envelope, view_run: bool) -> Value {
    let (required, optional): (&[&str], &[&str]) = match env.operation.as_str() {
        "run" => (&["sql"], &["page_size", "cursor_position"]),
        "check" => (&["sql"], &["cursor_position"]),
        "page" => (&["query_id", "offset"], &["page_size"]),
        "save_view" => (&["sql"], &["name"]),
        "load" => (&["reference"], &[]),
        "saved_list" => (&[], &["limit"]),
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
            if state.query_only && (options.save || options.name.is_some()) {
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
            let unsaved = !options.save
                && !view_run
                && state.admission.publication().is_some_and(|binding| {
                    binding.profile == crate::typed_publication::Profile::Native
                });
            let gate = if unsaved {
                &state.unsaved_run
            } else {
                &state.publication
            };
            let Ok(capture) = gate.read() else {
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
            let result_guard = if state.query_only {
                match state.writer.lock() {
                    Ok(guard) => Some(guard),
                    Err(_) => return fail("workbench_unavailable", "Result storage unavailable"),
                }
            } else {
                None
            };
            let result_conn: &Connection = result_guard.as_deref().unwrap_or(&conn);
            let prune = if unsaved {
                let legacy = state.publication.try_read();
                legacy.is_ok() && drop_expired(state, result_conn).is_err()
            } else {
                drop_expired(state, result_conn).is_err()
            };
            if prune {
                return fail(
                    "workbench_unavailable",
                    "Result cleanup failed; restart required",
                );
            }
            let mut log = None;
            let response = (|| {
                let selected = workbench_sql(&conn, sql);
                let Ok((columns, row_count)) =
                    conn.retain_streamed(&state._database, selected, &id, options.preview)
                else {
                    log = Some((
                        sql.to_owned(),
                        Some("query failed during execution"),
                        None,
                        None,
                    ));
                    return fail("query_error", "query failed during execution");
                };
                let names = conn.table_names(selected);
                let unknown_dependencies =
                    names.is_none() || sql.to_ascii_lowercase().contains("graph_table");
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
                    sql: selected.to_owned(),
                    preview: options.preview,
                    dependencies,
                    unknown_dependencies,
                    pinned: view_run,
                    released: false,
                };
                let page = if view_run {
                    Ok(result.metadata(&id))
                } else {
                    result_page(
                        result_conn,
                        &id,
                        &result,
                        0,
                        options.page_size,
                        &Grid::default(),
                    )
                };
                if page.is_err() {
                    let _ = result_conn.transaction(|| result_conn.remove_retained(&id));
                    log = Some((
                        sql.to_owned(),
                        Some("query result delivery failed"),
                        None,
                        None,
                    ));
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
                let mut page = page.unwrap();
                if options.save {
                    match saved::save(state, "query", sql, options.name.as_deref()) {
                        Ok(record) => page
                            .as_object_mut()
                            .unwrap()
                            .extend(record.as_object().unwrap().clone()),
                        Err(error) => {
                            if !view_run {
                                page["outcome"] = json!("partial");
                            }
                            page["save_error"] = json!(error.to_string());
                        }
                    }
                }
                log = Some((
                    sql.to_owned(),
                    None,
                    Some(row_count),
                    Some(result.columns.len() as u64),
                ));
                if view_run {
                    return json!({"result":page});
                }
                let read = |offset, size| {
                    result_page(result_conn, &id, &result, offset, size, &Grid::default())
                        .map_err(|_| "query result delivery failed".into())
                };
                json!({"result": delivery::deliver(state.fixture_directory.as_deref(), page,
                &options.result_delivery, &options.result_format, Some(read))})
            })();
            if let Some(record) = log {
                if unsaved {
                    let pending = state
                        .run_log
                        .read()
                        .unwrap_or_else(std::sync::PoisonError::into_inner);
                    drop(conn);
                    drop(capture);
                    state.log_attempt(record);
                    drop(pending);
                } else {
                    state.log_attempt(record);
                }
            }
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
        "schema" | "interface_call" => {
            let result = if env.operation == "schema" {
                crate::catalog::schema(state, &env.args, &env.kwargs)
            } else {
                if let [name, arguments] = env.args.as_slice()
                    && let Some(name) = name.as_str()
                    && (name.starts_with("workspace_") || name.starts_with("view_"))
                {
                    return crate::workspace::operation(state, name, arguments, &env.kwargs);
                }
                crate::catalog::log(state, &env.args, &env.kwargs)
            };
            match result {
                Ok(value) => json!({"result":value}),
                Err(error) => fail("value_error", &error.to_string()),
            }
        }
        "save_view" | "load" | "saved_list" => {
            match saved::operation(state, &env.operation, &env.args, env.kwargs) {
                Ok(value) => json!({"result":value}),
                Err(error) => fail("value_error", &error.to_string()),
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
            let Ok(_capture) = state.publication.read() else {
                return unavailable();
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
            if state.query_only {
                json!({"result":{"changed":true}})
            } else {
                json!({"result":null})
            }
        }
        _ => fail("value_error", "Operation is not supported by this Beta"),
    }
}

pub fn selector(target: &str) -> Option<&str> {
    let id = target.strip_prefix("workbench_results.").unwrap_or(target);
    let id = id.strip_prefix("query_").unwrap_or(id);
    valid_id(id).then_some(id)
}

pub enum Refresh<'a> {
    All,
    Graph,
    Atoms,
    AtomsWithWatcher,
    Observation(&'a [&'a str]),
    One(&'a str),
}

const GRAPH_TABLES: &[&str] = &[
    "anechoic",
    "import_nodes",
    "module_imports",
    "import_edges",
    "package_imports",
    "package_external_imports",
    "test_edges",
    "tested_by_edges",
    "import_read_issues",
    "implementation_rmedo",
    "component_metrics",
    "package_audit",
    "boundary_declarations",
    "code_access_findings",
    "state_effect_findings",
    "call_sites",
    "sources",
    "sites",
    "version",
    "realization_sources",
    "realization_files",
    "realization_bindings",
    "realization_source_generation",
    "realization_binding_generation",
    "ingestion_issues_realization",
    "package_tests",
    "package_tested_by",
    "component_tests",
    "component_tested_by",
    "packages",
    "spec_bind_entries",
    "realization_import_occurrences",
    "realization_import_sites",
    "realization_scan_cache_version",
    "realization_nodes",
    "realization_test_edges",
    "realization_tested_by_edges",
    "legacy_realization_read_issues",
    "realization_edges",
    "issues_packages",
    "issues_realization",
];

pub(crate) fn membership(state: &State) -> crate::database::Result<BTreeSet<(String, String)>> {
    let registry = state
        .results
        .lock()
        .map_err(|_| "Result registry unavailable")?;
    Ok(registry
        .iter()
        .map(|(id, result)| (id.clone(), result.physical_id.clone()))
        .collect())
}

pub(crate) type StagedRefresh = Vec<(String, String, Retained)>;

pub fn stage_refresh(
    state: &State,
    conn: &Connection,
    scope: Refresh<'_>,
) -> crate::database::Result<StagedRefresh> {
    let registry = state
        .results
        .lock()
        .map_err(|_| "Result registry unavailable")?;
    let live = retained_ids(&registry, state.result_ttl);
    let selected = if let Refresh::One(id) = scope {
        Some(
            live.iter()
                .find(|key| key.as_str() == id)
                .or_else(|| live.iter().find(|key| registry[*key].physical_id == id))
                .ok_or("unknown query_id")?
                .to_string(),
        )
    } else {
        None
    };
    let mut affected: BTreeSet<String> = match scope {
        Refresh::All | Refresh::One(_) => BTreeSet::new(),
        Refresh::Graph => GRAPH_TABLES.iter().map(|s| (*s).to_owned()).collect(),
        Refresh::Observation(tables) => tables.iter().map(|s| (*s).to_owned()).collect(),
        Refresh::Atoms | Refresh::AtomsWithWatcher => [
            "atoms",
            "relations",
            "native_references",
            "components",
            "component_seeds",
            "atom_schema_issues",
            "scope_units",
            "reference",
            "native_exact_refs",
            "native_frontier",
            "atom_carriers",
            "source_generations",
            "anechoic",
            "component_metrics",
            "package_audit",
            "ingestion_issues_atoms",
            "runtime_diagnostics",
            "atom_projection_carriers",
            "atom_projection_checkpoint",
            "atom_reference_lookup",
            "atom_references",
            "atom_graph_relations",
            "tickets",
            "packages",
            "issues_atoms",
            "issues_packages",
            "issues_realization",
            "atom_parse_issues",
            "atom_declared_carrier_issues",
            "atom_physical_carrier_issues",
            "atom_duplicate_revision_issues",
        ]
        .into_iter()
        .map(str::to_owned)
        .collect(),
    };
    if matches!(scope, Refresh::AtomsWithWatcher) {
        affected.insert("change_log".to_owned());
    }
    let mut candidates: Vec<_> = live
        .into_iter()
        .map(|id| (id.clone(), registry[&id].clone()))
        .collect();
    drop(registry);
    candidates.sort_by_key(|(_, result)| result.created);
    let mut staged = Vec::new();
    for (old, mut result) in candidates {
        let table = format!("query_{}", result.physical_id);
        if !matches!(scope, Refresh::All)
            && selected.as_ref() != Some(&old)
            && (affected.is_empty()
                || (result.dependencies.is_disjoint(&affected) && !result.unknown_dependencies))
        {
            continue;
        }
        (result.columns, result.row_count) =
            conn.refresh_retained(&result.sql, &result.physical_id, result.preview)?;
        affected.insert(table);
        staged.push((old, Uuid::new_v4().simple().to_string(), result));
    }
    Ok(staged)
}

pub(crate) fn install_refresh(
    state: &State,
    registry: &mut std::collections::HashMap<String, Retained>,
    workspace: &mut crate::workspace::WorkspaceResults,
    staged: StagedRefresh,
    preserve_ids: bool,
) -> std::collections::BTreeMap<String, String> {
    let mut ids = std::collections::BTreeMap::new();
    for (old, new, result) in staged {
        let new = if preserve_ids { old.clone() } else { new };
        registry.remove(&old);
        if result.visible(state.result_ttl) {
            workspace.replace(&old, result.metadata(&new));
            ids.insert(old, new.clone());
        }
        registry.insert(new, result);
    }
    ids
}
