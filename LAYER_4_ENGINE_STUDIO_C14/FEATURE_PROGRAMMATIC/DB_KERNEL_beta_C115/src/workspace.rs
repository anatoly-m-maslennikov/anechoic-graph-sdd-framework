use crate::{
    State,
    database::{Connection, Result},
    results, saved,
};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value, json};
use std::collections::{BTreeSet, HashMap};
use uuid::Uuid;

#[derive(Default)]
pub struct WorkspaceResults(HashMap<String, Value>);

impl WorkspaceResults {
    pub fn replace(&mut self, old: &str, replacement: Value) {
        for result in self.0.values_mut() {
            if result["query_id"] == old {
                *result = replacement.clone();
            }
        }
    }
}

#[derive(Deserialize, Serialize)]
struct Document {
    active_view_id: String,
    views: Vec<View>,
}

#[derive(Deserialize, Serialize)]
struct View {
    id: String,
    sql: String,
    cursor_position: u64,
    revision: u64,
    #[serde(skip_serializing_if = "Option::is_none")]
    name: Option<String>,
}

impl View {
    fn new() -> Self {
        Self {
            id: Uuid::now_v7().to_string(),
            sql: String::new(),
            cursor_position: 0,
            revision: 0,
            name: None,
        }
    }

    fn response(&self, results: &WorkspaceResults, sql: bool) -> Value {
        let mut response = json!(self);
        if !sql {
            response.as_object_mut().unwrap().remove("sql");
        }
        if let Some(result) = results.0.get(&self.id) {
            response["result"] = result.clone();
        }
        response
    }
}

impl Document {
    fn new() -> Self {
        let view = View::new();
        Self {
            active_view_id: view.id.clone(),
            views: vec![view],
        }
    }

    fn index(&self, id: &str) -> Result<usize> {
        self.views
            .iter()
            .position(|view| view.id == id)
            .ok_or_else(|| "unknown view_id".into())
    }

    fn response(
        &self,
        id: &str,
        results: &WorkspaceResults,
        root: Option<&std::path::Path>,
    ) -> Value {
        let mut reply = json!({
            "workspace_id":id, "active_view_id":self.active_view_id,
            "views":self.views.iter().map(|view| view.response(results, root.is_some())).collect::<Vec<_>>(),
        });
        if let Some(root) = root {
            reply["project_root"] = json!(root);
        }
        reply
    }
}

pub fn init(conn: &Connection) -> Result<()> {
    conn.exec(
        "CREATE TABLE IF NOT EXISTS c115_private.workspaces (
        workspace_id VARCHAR PRIMARY KEY, document VARCHAR NOT NULL
    )",
    )
}

fn read(state: &State, id: &str) -> Result<Option<Document>> {
    let reader = results::reader(state).map_err(|_| "workspace is unavailable")?;
    let rows = reader.read_params(
        "SELECT document FROM c115_private.workspaces WHERE workspace_id = ?",
        &[json!(id)],
    )?;
    rows.first()
        .map(|row| {
            let document: Document =
                serde_json::from_str(row[0].as_str().ok_or("workspace is unavailable")?)?;
            if document.views.is_empty() || document.index(&document.active_view_id).is_err() {
                return Err("workspace is unavailable".into());
            }
            Ok(document)
        })
        .transpose()
}

fn write(state: &State, id: &str, document: &Document) -> Result<()> {
    let writer = state
        .writer
        .lock()
        .map_err(|_| "workspace is unavailable")?;
    writer.execute_write(
        "INSERT OR REPLACE INTO c115_private.workspaces VALUES (?, ?)",
        &[json!(id), json!(serde_json::to_string(document)?)],
    )
}

fn text<'a>(args: &'a Map<String, Value>, field: &str, nonempty: bool) -> Result<&'a str> {
    args.get(field)
        .and_then(Value::as_str)
        .filter(|s| !nonempty || !s.trim().is_empty())
        .ok_or_else(|| {
            format!(
                "{field} must be {}string",
                if nonempty { "a non-empty " } else { "a " }
            )
            .into()
        })
}

fn optional_text<'a>(args: &'a Map<String, Value>, field: &str) -> Result<Option<&'a str>> {
    args.get(field)
        .filter(|v| !v.is_null())
        .map(|_| text(args, field, false))
        .transpose()
}

fn number(args: &Map<String, Value>, field: &str) -> Result<u64> {
    args.get(field)
        .and_then(Value::as_u64)
        .ok_or_else(|| format!("{field} must be a non-negative integer").into())
}

fn arguments<'a>(op: &str, args: &'a Value) -> Result<&'a Map<String, Value>> {
    let (required, optional): (&[&str], &[&str]) = match op {
        "workspace_list" => (&[], &[]),
        "workspace_open" => (&["session_id"], &[]),
        "workspace_get" | "view_list" => (&["workspace_id"], &[]),
        "view_create" => (&["workspace_id"], &["position", "name"]),
        "view_get" | "view_focus" | "view_duplicate" | "view_remove" | "view_save" => {
            (&["workspace_id", "view_id"], &[])
        }
        "view_rename" => (&["workspace_id", "view_id", "name"], &[]),
        "view_update" => (
            &["workspace_id", "view_id", "sql", "expected_revision"],
            &["cursor_position"],
        ),
        "view_check" => (&["workspace_id", "view_id"], &["cursor_position"]),
        "view_run" => (
            &["workspace_id", "view_id"],
            &["cursor_position", "preview", "save", "name"],
        ),
        "view_fetch" => (
            &["workspace_id", "view_id"],
            &[
                "offset",
                "page_size",
                "preview",
                "grid",
                "result_delivery",
                "result_format",
            ],
        ),
        _ => return Err("unknown Workbench interface operation".into()),
    };
    args.as_object()
        .filter(|fields| {
            required.iter().all(|key| fields.contains_key(*key))
                && fields
                    .keys()
                    .all(|key| required.contains(&key.as_str()) || optional.contains(&key.as_str()))
        })
        .ok_or_else(|| format!("invalid {op} arguments").into())
}

pub fn operation(state: &State, op: &str, args: &Value, kwargs: &Value) -> Value {
    if !kwargs.as_object().is_some_and(|v| v.is_empty()) {
        return results::fail("value_error", "Invalid interface arguments");
    }
    let reply = arguments(op, args).and_then(|args| execute(state, op, args));
    match reply {
        Ok(reply) => reply,
        Err(error) => results::fail("value_error", &error.to_string()),
    }
}

fn execute(state: &State, op: &str, args: &Map<String, Value>) -> Result<Value> {
    let mut results = state
        .workspaces
        .lock()
        .map_err(|_| "workspace is unavailable")?;
    let root = state
        .admission
        .publication()
        .map(|binding| binding.selection.root.as_path())
        .or(state.fixture_directory.as_deref());

    if op == "workspace_list" {
        let reader = results::reader(state).map_err(|_| "workspace is unavailable")?;
        let rows = reader
            .read("SELECT workspace_id FROM c115_private.workspaces ORDER BY workspace_id")?;
        return Ok(
            json!({"result":{"items":rows.iter().map(|row| json!({"workspace_id":row[0]})).collect::<Vec<_>>()}}),
        );
    }
    let id = text(
        args,
        if op == "workspace_open" {
            "session_id"
        } else {
            "workspace_id"
        },
        true,
    )?;
    let document = read(state, id)?;
    let mut document = match document {
        Some(document) => document,
        None if op == "workspace_open" => {
            let document = Document::new();
            write(state, id, &document)?;
            document
        }
        None => return Err("unknown workspace_id".into()),
    };
    let view_index = args
        .get("view_id")
        .map(|_| text(args, "view_id", true).and_then(|v| document.index(v)))
        .transpose()?;
    let response = match op {
        "workspace_open" | "workspace_get" => document.response(id, &results, root),
        "view_list" => document.response(id, &results, None),
        "view_create" | "view_duplicate" => {
            let mut view = View::new();
            let position = if let Some(source) = view_index {
                let names: BTreeSet<_> = document
                    .views
                    .iter()
                    .enumerate()
                    .map(|(i, v)| v.name.clone().unwrap_or_else(|| format!("View {}", i + 1)))
                    .collect();
                let prior = &document.views[source];
                let base = prior
                    .name
                    .clone()
                    .unwrap_or_else(|| format!("View {}", source + 1));
                view.name = (1..)
                    .map(|n| format!("{base}({n})"))
                    .find(|name| !names.contains(name));
                view.sql = prior.sql.clone();
                view.cursor_position = prior.cursor_position;
                source + 1
            } else {
                view.name = optional_text(args, "name")?
                    .filter(|s| !s.trim().is_empty())
                    .map(str::to_owned);
                match args.get("position").map_or(Some("last"), Value::as_str) {
                    Some("first") => 0,
                    Some("last") => document.views.len(),
                    _ => return Err("position must be first or last".into()),
                }
            };
            document.active_view_id = view.id.clone();
            document.views.insert(position, view);
            write(state, id, &document)?;
            let mut response = document.response(id, &results, root);
            response["view_id"] = json!(document.active_view_id);
            response
        }
        "view_focus" => {
            document.active_view_id = document.views[view_index.unwrap()].id.clone();
            write(state, id, &document)?;
            json!({"workspace_id":id,"active_view_id":document.active_view_id})
        }
        "view_remove" => {
            if document.views.len() == 1 {
                return Err("cannot remove the last view".into());
            }
            let view = document.views.remove(view_index.unwrap());
            if document.active_view_id == view.id {
                document.active_view_id = document.views[0].id.clone();
            }
            write(state, id, &document)?;
            if let Some(prior) = results.0.remove(&view.id)
                && let Some(error) = release(state, &prior, "unpin")
            {
                return Ok(error);
            }
            document.response(id, &results, None)
        }
        "view_update" | "view_rename" | "view_get" => {
            let index = view_index.unwrap();
            let view = &mut document.views[index];
            match op {
                "view_update" => {
                    if view.revision != number(args, "expected_revision")? {
                        return Err("expected_revision does not match".into());
                    }
                    view.sql = text(args, "sql", false)?.to_owned();
                    if args.contains_key("cursor_position") {
                        view.cursor_position = number(args, "cursor_position")?;
                    }
                    view.revision = view
                        .revision
                        .checked_add(1)
                        .ok_or("maximum View revision reached")?;
                    write(state, id, &document)?;
                }
                "view_rename" => {
                    let name = text(args, "name", false)?;
                    view.name = (!name.trim().is_empty()).then(|| name.to_owned());
                    write(state, id, &document)?;
                }
                _ => {}
            }
            let view = &document.views[index];
            let mut response = view.response(&results, true);
            identify(&mut response, id, &view.id);
            response
        }
        "view_save" => {
            let view = &document.views[view_index.unwrap()];
            let mut response = saved::save(state, "view", &view.sql, view.name.as_deref())?;
            identify(&mut response, id, &view.id);
            response
        }
        "view_check" | "view_fetch" | "view_run" => {
            return query(
                state,
                id,
                &document.views[view_index.unwrap()],
                op,
                args,
                &mut results,
            );
        }
        _ => return Err("unknown Workbench interface operation".into()),
    };
    Ok(json!({"result":response}))
}

fn query(
    state: &State,
    id: &str,
    view: &View,
    op: &str,
    args: &Map<String, Value>,
    results: &mut WorkspaceResults,
) -> Result<Value> {
    let mut options = args.clone();
    options.remove("workspace_id");
    options.remove("view_id");
    let (operation, arguments) = match op {
        "view_fetch" => {
            let result = results
                .0
                .get(&view.id)
                .ok_or("view has no current result")?;
            let query_id = result["query_id"]
                .as_str()
                .ok_or("view has no current result")?;
            let offset = options.remove("offset").unwrap_or(json!(0));
            if !offset.is_u64() {
                return Err("offset must be a non-negative integer".into());
            }
            if options.get("grid").is_some_and(|v| !v.is_object()) {
                return Err("grid must be an object".into());
            }
            ("page", vec![json!(query_id), offset])
        }
        "view_run" => {
            let save = options
                .get("save")
                .map_or(Some(false), Value::as_bool)
                .ok_or("save must be a boolean")?;
            if optional_text(args, "name")?.is_some() && !save {
                return Err("name is only supported when save is true".into());
            }
            if options
                .get("preview")
                .is_some_and(|v| !v.is_null() && !v.is_u64())
            {
                return Err("preview must be a non-negative integer".into());
            }
            let cursor = options
                .get("cursor_position")
                .filter(|v| !v.is_null())
                .map(|_| number(args, "cursor_position"))
                .transpose()?;
            results::validate_cursor(&view.sql, cursor)?;
            if let Some(prior) = results.0.get(&view.id)
                && let Some(error) = release(state, prior, "drop")
            {
                return Ok(error);
            }
            results.0.remove(&view.id);
            ("run", vec![json!(view.sql)])
        }
        _ => ("check", vec![json!(view.sql)]),
    };
    let mut reply = results::workspace_query(state, operation, arguments, Value::Object(options));
    if op == "view_run" {
        if reply["error"]["code"] == "query_error" {
            reply = json!({"result":{"status":"failed","error":reply["error"]["message"],
                "query_id":null,"row_count":null,"column_count":null}});
        }
        if let Some(result) = reply.get_mut("result") {
            results.0.insert(view.id.clone(), json!({
                "status":result["status"], "error":result["error"], "query_id":result["query_id"],
                "row_count":result["row_count"], "column_count":result["column_count"],
            }));
            result["revision"] = json!(view.revision);
        }
    }
    if let Some(result) = reply.get_mut("result") {
        identify(result, id, &view.id);
    }
    Ok(reply)
}

fn identify(result: &mut Value, workspace: &str, view: &str) {
    result["workspace_id"] = json!(workspace);
    result["view_id"] = json!(view);
}

fn release(state: &State, result: &Value, op: &str) -> Option<Value> {
    let id = result["query_id"].as_str()?;
    let reply = results::workspace_query(state, op, vec![json!(id)], json!({}));
    (reply.get("error").is_some() && reply["error"]["message"] != "unknown query_id")
        .then_some(reply)
}
