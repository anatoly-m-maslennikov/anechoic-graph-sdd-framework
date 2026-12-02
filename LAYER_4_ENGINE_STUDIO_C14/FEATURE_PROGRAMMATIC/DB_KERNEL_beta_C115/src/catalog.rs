use crate::{State, database::Result, results};
use serde_json::{Map, Value, json};

pub fn schema(state: &State, args: &[Value], kwargs: &Value) -> Result<Value> {
    if !args.is_empty() || !kwargs.as_object().is_some_and(|o| o.is_empty()) {
        return Err("Invalid schema arguments".into());
    }
    let conn = results::reader(state).map_err(|_| "Workbench unavailable")?;
    let rows = conn.read(
        "SELECT table_name, column_name, data_type FROM information_schema.columns
         WHERE table_catalog = current_database() AND table_schema = 'main' AND table_name IN (
             'atoms','relations','native_references','components','component_seeds',
             'change_log','query_log','live_runs','runtime_diagnostics','work_journal',
             'import_nodes','module_imports','import_edges','package_imports','package_external_imports',
             'test_edges','tested_by_edges','import_read_issues','implementation_rmedo',
             'component_metrics','package_audit','boundary_declarations','code_access_findings',
             'state_effect_findings','call_sites','atom_parse_issues','atom_schema_issues',
             'atom_declared_carrier_issues','atom_physical_carrier_issues','atom_duplicate_revision_issues'
         ) ORDER BY table_name, ordinal_position",
    )?;
    let mut tables = Map::new();
    for row in rows {
        let table = row[0].as_str().ok_or("Invalid table name")?;
        let mut column = json!({"name":row[1],"type":row[2]});
        if table == "atoms" && row[1] == "header.state.status" {
            let statuses = conn.read(
                "SELECT DISTINCT \"header.state.status\" FROM main.atoms
                 WHERE \"header.state.status\" IS NOT NULL ORDER BY 1",
            )?;
            if !statuses.is_empty() {
                column["values"] = json!(
                    statuses
                        .into_iter()
                        .map(|row| row[0].clone())
                        .collect::<Vec<_>>()
                );
            }
        }
        tables
            .entry(table)
            .or_insert(json!([]))
            .as_array_mut()
            .unwrap()
            .push(column);
    }
    Ok(json!({"tables":tables}))
}

pub fn log(state: &State, args: &[Value], kwargs: &Value) -> Result<Value> {
    let [name, arguments] = args else {
        return Err("Invalid interface arguments".into());
    };
    let parameters = arguments.as_object().ok_or("Invalid interface arguments")?;
    if !kwargs.as_object().is_some_and(|o| o.is_empty()) {
        return Err("Invalid interface arguments".into());
    }
    let reader = results::reader(state).map_err(|_| "Workbench unavailable")?;
    let query =
        "SELECT log_id, strftime(\"at\" AT TIME ZONE 'UTC', '%Y-%m-%dT%H:%M:%S.%f') || '+00:00',
                         sql, outcome, error, row_count, column_count
                 FROM query_log_records WHERE \"at\" > current_timestamp - INTERVAL 48 HOURS";
    let value = |row: &[Value]| {
        json!({"log_id":row[0], "at":row[1], "sql":row[2],
        "outcome":row[3], "error":row[4], "row_count":row[5], "column_count":row[6]})
    };
    match name.as_str() {
        Some("query_log_list") if parameters.keys().all(|key| key == "limit") => {
            let limit = parameters
                .get("limit")
                .map_or(Some(20), Value::as_u64)
                .filter(|n| (1..=1000).contains(n))
                .ok_or("limit must be an integer from 1 to 1000")?;
            let rows = reader.read(&format!(
                "{query} ORDER BY \"at\" DESC, log_id DESC LIMIT {limit}"
            ))?;
            Ok(json!({"items":rows.iter().map(|row| value(row)).collect::<Vec<_>>()}))
        }
        Some("query_log_get") if parameters.len() == 1 => {
            let id = parameters
                .get("log_id")
                .and_then(Value::as_str)
                .filter(|s| !s.is_empty())
                .ok_or("log_id must be a non-empty string")?;
            let rows = reader.read_params(&format!("{query} AND log_id = ?"), &[json!(id)])?;
            rows.first()
                .map(|row| value(row))
                .ok_or_else(|| "unknown log_id".into())
        }
        _ => Err("unknown Workbench interface operation".into()),
    }
}
