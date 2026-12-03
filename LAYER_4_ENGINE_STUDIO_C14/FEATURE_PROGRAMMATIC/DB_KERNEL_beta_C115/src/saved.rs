use crate::{State, database::Result, results};
use serde::Deserialize;
use serde_json::{Value, json};
use uuid::Uuid;

const COLUMNS: &str = "saved_query_id, kind, sql, saved_at, name";

#[derive(Default, Deserialize)]
#[serde(deny_unknown_fields)]
struct Options {
    #[serde(default)]
    name: Option<String>,
}

pub fn init(conn: &crate::database::Connection) -> Result<()> {
    conn.exec("CREATE SCHEMA IF NOT EXISTS c115_private")?;
    conn.exec(
        "CREATE TABLE IF NOT EXISTS c115_private.saved_queries (
        saved_query_id VARCHAR PRIMARY KEY, kind VARCHAR NOT NULL, sql VARCHAR NOT NULL,
        saved_at VARCHAR NOT NULL, name VARCHAR
    )",
    )
}

pub fn save(state: &State, kind: &str, sql: &str, name: Option<&str>) -> Result<Value> {
    let id = Uuid::now_v7().to_string();
    let writer = state
        .writer
        .lock()
        .map_err(|_| "Bookmark store unavailable")?;
    let params = [
        json!(id),
        json!(kind),
        json!(sql),
        json!(name.filter(|s| !s.trim().is_empty())),
    ];
    let record = writer.transaction(|| {
        writer.execute_write("INSERT INTO c115_private.saved_queries VALUES
            (?, ?, ?, strftime(current_timestamp AT TIME ZONE 'UTC', '%Y-%m-%dT%H:%M:%S.%f') || '+00:00', ?)",
            &params)?;
        let rows = writer.read_params_in_transaction(&format!(
            "SELECT {COLUMNS} FROM c115_private.saved_queries WHERE saved_query_id = ?"
        ), &[json!(id)])?;
        rows.into_iter().next().ok_or_else(|| "Saved query was not stored".into())
    })?;
    Ok(record_value(&record, false))
}

fn record_value(row: &[Value], preview: bool) -> Value {
    let mut record = json!({"saved_query_id":row[0], "kind":row[1], "saved_at":row[3]});
    if preview {
        let text = row[2]
            .as_str()
            .unwrap_or_default()
            .split_whitespace()
            .collect::<Vec<_>>()
            .join(" ");
        record["preview"] = json!(text.chars().take(150).collect::<String>());
    } else {
        record["sql"] = row[2].clone();
    }
    if !row[4].is_null() {
        record["name"] = row[4].clone();
    }
    record
}

pub fn operation(state: &State, op: &str, args: &[Value], kwargs: Value) -> Result<Value> {
    if op == "save_view" {
        let options: Options = serde_json::from_value(kwargs)?;
        let [sql] = args else {
            return Err("Invalid saved View SQL".into());
        };
        return save(
            state,
            "view",
            sql.as_str().ok_or("Invalid saved View SQL")?,
            options.name.as_deref(),
        );
    }
    let kwargs = kwargs.as_object().ok_or("Invalid saved query arguments")?;
    if kwargs
        .keys()
        .any(|key| op != "saved_list" || key != "limit")
    {
        return Err("Invalid saved query arguments".into());
    }
    let conn = results::reader(state).map_err(|_| "Bookmark store unavailable")?;
    if op == "load" {
        let [reference] = args else {
            return Err("saved query reference is invalid".into());
        };
        let reference = reference
            .as_str()
            .ok_or("saved query reference is invalid")?;
        let id = if let Some((_, query)) = reference.split_once('?') {
            let mut ids = query
                .split('#')
                .next()
                .unwrap_or_default()
                .split('&')
                .filter_map(|pair| pair.strip_prefix("query="));
            let id = ids.next().ok_or("saved query reference is invalid")?;
            if ids.next().is_some() {
                return Err("saved query reference is invalid".into());
            }
            id
        } else {
            reference
        };
        if !Uuid::parse_str(id)
            .is_ok_and(|uuid| uuid.get_version_num() == 7 && uuid.to_string() == id)
        {
            return Err("saved query reference is invalid".into());
        }
        let rows = conn.read_params(
            &format!("SELECT {COLUMNS} FROM c115_private.saved_queries WHERE saved_query_id = ?"),
            &[json!(id)],
        )?;
        return rows
            .first()
            .map(|row| record_value(row, false))
            .ok_or_else(|| "saved query is unavailable".into());
    }
    if !args.is_empty() {
        return Err("Invalid saved query arguments".into());
    }
    let limit = kwargs
        .get("limit")
        .map_or(Some(20), Value::as_u64)
        .filter(|n| (1..=1000).contains(n))
        .ok_or("limit must be an integer from 1 to 1000")?;
    let rows = conn.read(&format!(
        "SELECT {COLUMNS} FROM c115_private.saved_queries ORDER BY saved_at DESC, saved_query_id DESC LIMIT {limit}"
    ))?;
    Ok(json!({"items": rows.iter().map(|row| record_value(row, true)).collect::<Vec<_>>()}))
}
