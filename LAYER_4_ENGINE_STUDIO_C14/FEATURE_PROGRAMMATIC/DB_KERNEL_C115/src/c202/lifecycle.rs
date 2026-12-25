//! Owner-pinned C209 grants. A wire reference is never a file selector.
use super::native::{self, Handle, Registry};

use serde::Deserialize;
use serde_json::{Value, json};
use std::{collections::{HashMap, HashSet}, fs, os::unix::fs::MetadataExt, path::{Path, PathBuf}};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Config {
    server_instance: String,
    create_database: Vec<Binding>,
    open_database: Vec<Binding>,
    #[serde(default)]
    execute_query: Vec<ExecutionBinding>,
}

#[derive(Clone, Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Binding {
    caller: String,
    original_component: String,
    bearer: String,
    project: String,
    runtime: String,
    instance_id: String,
    database: String,
    storage_id: String,
    target: String,
    operation: String,
    pub(super) authority_ref: String,
    pub(super) path: PathBuf,
    #[serde(default)]
    mode: Option<String>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Call {
    pub(super) original_component: String,
    pub(super) project: String,
    pub(super) runtime: String,
    pub(super) instance_id: String,
    pub(super) invocation_id: String,
    pub(super) database: String,
    pub(super) storage_id: String,
    target: String,
    operation: String,
    authority_ref: String,
    #[serde(default)]
    pub(super) mode: Option<String>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct ExecutionBinding {
    caller: String,
    original_component: String,
    bearer: String,
    project: String,
    runtime: String,
    instance_id: String,
    database: String,
    storage_id: String,
    target: String,
    operation: String,
    authority_ref: String,
    open_authority_ref: String,
    mode: String,
    #[serde(default)]
    internal_batch: bool,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Statement {
    pub(super) sql: String,
    #[serde(default)]
    pub(super) parameters: Vec<Value>,
}

#[derive(Deserialize)]
#[serde(tag = "kind", rename_all = "lowercase", deny_unknown_fields)]
pub(super) enum Execution {
    Read { statement: Statement },
    Transaction { transaction_id: String, statements: Vec<Statement> },
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct ExecuteCall {
    original_component: String,
    project: String,
    runtime: String,
    instance_id: String,
    pub(super) invocation_id: String,
    database: String,
    storage_id: String,
    target: String,
    operation: String,
    authority_ref: String,
    pub(super) connection_id: String,
    pub(super) execution: Execution,
}

pub(super) type Reply = (u16, &'static str, Value);
pub(super) fn failure(status: u16, reason: &'static str, code: &str, message: &str, invocation: Option<&str>) -> Reply {
    let mut body = json!({"error":{"code":code,"message":message}});
    if let Some(id) = invocation { body["invocation_id"] = json!(id); }
    (status, reason, body)
}

// C209 is the authenticated transport peer. The Runtime grants carry the
// original component; an individual request cannot change that binding.
fn admitted_component(component: &str, mode: Option<&str>) -> bool {
    let writes = matches!(component,
        "C201" | "C204" | "C211" | "C212" | "C213" | "C214" | "C215" | "C216" | "C217" | "C221");
    match mode {
        None => component == "C201", // provision
        Some("RO") => writes || matches!(component, "C206" | "C218"),
        Some("RW") => writes,
        _ => false,
    }
}

fn stage_one_batch_operation(component: &str, operation: &str) -> bool {
    matches!((component, operation),
        ("C201", "start_project" | "dispatch_processor") | ("C211", "load_anechoic") |
        ("C204", "prepare_schema" | "materialize_current_hashes" | "cleanup_staging" | "apply_retention") |
        ("C211" | "C213" | "C214" | "C215" | "C217", "prepare_schema") |
        ("C217", "publish_atoms_and_relations") | ("C213", "build_model" | "bootstrap_model") |
        ("C214", "compileStructure") | ("C215", "publishToBeGraph"))
}

pub(super) struct IssuedHandle {
    pub(super) connection_id: String,
    pub(super) native: Handle,
}

pub(super) struct State {
    config: Config,
    pub(super) registry: Registry,
    // Keyed by the unique open grant reference, not by an unscoped caller ID.
    // A handle alone is not authorization for native execution.
    pub(super) issued: HashMap<String, IssuedHandle>,
    pub(super) server_instance: String,
}

impl State {
    pub(super) fn server_instance(&self) -> &str {
        &self.server_instance
    }

    pub(super) fn load(file: &Path) -> Result<Self, Box<dyn std::error::Error + Send + Sync>> {
        let metadata = fs::symlink_metadata(file)?;
        let parent = file.parent().ok_or("C202 grants need a parent directory")?;
        let directory = fs::symlink_metadata(parent)?;
        if !file.is_absolute() || !metadata.is_file() || metadata.uid() != unsafe { crate::getuid() }
            || metadata.mode() & 0o077 != 0 || file.canonicalize()? != file
            || !directory.is_dir() || directory.uid() != unsafe { crate::getuid() }
            || directory.mode() & 0o077 != 0 || parent.canonicalize()? != parent
        {
            return Err("C202 grants must be an owner-only regular file in a private canonical directory".into());
        }
        let config: Config = serde_json::from_slice(&fs::read(file)?)?;
        let mut refs = HashSet::new();
        for (route, bindings) in [("create_database", &config.create_database), ("open_database", &config.open_database)] {
            for binding in bindings {
                if binding.caller != "C209" || binding.bearer.len() < 32
                    || !binding.bearer.bytes().all(|b| b.is_ascii_alphanumeric() || b"-_".contains(&b))
                    || [binding.project.as_str(), &binding.runtime, &binding.instance_id,
                        &binding.database, &binding.storage_id, &binding.target, &binding.operation,
                        &binding.authority_ref].iter().any(|v| v.is_empty())
                    || !admitted_component(&binding.original_component, binding.mode.as_deref())
                    || !binding.path.is_absolute() || binding.path.file_name().is_none()
                    || (route == "create_database" && binding.mode.is_some())
                    || (route == "open_database" && !matches!(binding.mode.as_deref(), Some("RO" | "RW")))
                    || !refs.insert((route, binding.authority_ref.as_str()))
                {
                    return Err("Invalid or ambiguous C202 owner grant".into());
                }
            }
        }
        let mut execute_refs = HashSet::new();
        for binding in &config.execute_query {
            let opening = config.open_database.iter().find(|open| open.authority_ref == binding.open_authority_ref);
            if binding.caller != "C209" || binding.bearer.len() < 32
                || !binding.bearer.bytes().all(|b| b.is_ascii_alphanumeric() || b"-_".contains(&b))
                || [binding.project.as_str(), &binding.runtime, &binding.instance_id,
                    &binding.database, &binding.storage_id, &binding.target, &binding.operation,
                    &binding.authority_ref, &binding.open_authority_ref].iter().any(|v| v.is_empty())
                || !admitted_component(&binding.original_component, Some(binding.mode.as_str()))
                || (binding.internal_batch && (binding.mode != "RW"
                    || !stage_one_batch_operation(&binding.original_component, &binding.operation)))
                || !execute_refs.insert(binding.authority_ref.as_str())
                || !opening.is_some_and(|open| open.caller == binding.caller
                    && open.original_component == binding.original_component && open.project == binding.project && open.runtime == binding.runtime
                    && open.instance_id == binding.instance_id && open.database == binding.database
                    && open.storage_id == binding.storage_id && open.target == binding.target
                    && open.mode.as_deref() == Some(binding.mode.as_str()))
            {
                return Err("Invalid or ambiguous C202 execution grant".into());
            }
        }
        // The Runtime that starts the server provisions a fresh instance pin
        // alongside the grants and can verify that pin in create receipts.
        let instance_id = uuid::Uuid::parse_str(&config.server_instance)?;
        let server_instance = instance_id.to_string();
        if instance_id.get_version_num() != 4 || server_instance != config.server_instance {
            return Err("C202 owner grants require a fresh v4 server instance UUID".into());
        }
        Ok(Self { config, registry: Registry::default(), issued: HashMap::new(), server_instance })
    }

    pub(super) fn admit_execution(&self, caller: Option<&str>, bearer: Option<&str>, body: &[u8]) -> Result<(&crate::database::Connection, &str, bool, ExecuteCall), Reply> {
        let call: ExecuteCall = match serde_json::from_slice(body) {
            Ok(call) => call,
            Err(_) => return Err(failure(400, "Bad Request", "invalid_input", "Invalid execution call", None)),
        };
        let id = call.invocation_id.as_str();
        if id.trim().is_empty() || id.len() > 256 || [call.project.as_str(), &call.runtime, &call.instance_id,
            &call.database, &call.storage_id, &call.target, &call.operation,
            &call.authority_ref, &call.connection_id, &call.original_component].iter().any(|v| v.is_empty()) {
            return Err(failure(400, "Bad Request", "invalid_input", "Invalid execution call", Some(id)));
        }
        let Some(binding) = self.config.execute_query.iter().find(|b| b.authority_ref == call.authority_ref
            && b.project == call.project && b.runtime == call.runtime && b.instance_id == call.instance_id
            && b.database == call.database && b.storage_id == call.storage_id && b.target == call.target
            && b.operation == call.operation && b.original_component == call.original_component
            && caller == Some(b.caller.as_str())
            && bearer.is_some_and(|token| crate::admission::equal(token.as_bytes(), b.bearer.as_bytes()))) else {
            return Err(failure(403, "Forbidden", "database_grant_denied", "Database grant denied", Some(id)));
        };
        let Some(issued) = self.issued.get(&binding.open_authority_ref) else {
            return Err(failure(403, "Forbidden", "database_grant_denied", "Database connection not issued", Some(id)));
        };
        if issued.connection_id != call.connection_id
            || (binding.mode == "RO" && issued.native.mode != native::Mode::Ro)
            || (binding.mode == "RW" && issued.native.mode != native::Mode::Rw)
        {
            return Err(failure(403, "Forbidden", "database_grant_denied", "Database connection denied", Some(id)));
        }
        let Some(connection) = self.registry.connection(&issued.native) else {
            return Err(failure(503, "Service Unavailable", "database_unavailable", "Database connection unavailable", Some(id)));
        };
        Ok((connection, &binding.mode, binding.internal_batch, call))
    }

    pub(super) fn admit_call(&self, route: &str, caller: Option<&str>, bearer: Option<&str>, body: &[u8]) -> Result<(Call, Binding), Reply> {
        // Parse the typed request directly so duplicate keys are refused
        // instead of collapsed through a generic JSON value first.
        let call: Call = match serde_json::from_slice(body) {
            Ok(c) => c,
            Err(_) => return Err(failure(400, "Bad Request", "invalid_input", "Invalid database call", None)),
        };
        let id = call.invocation_id.as_str();
        if id.is_empty() || [call.project.as_str(), &call.runtime, &call.instance_id, &call.database,
            &call.storage_id, &call.target, &call.operation, &call.authority_ref, &call.original_component]
                .iter().any(|v| v.is_empty())
            || (route == "create_database" && call.mode.is_some())
            || (route == "open_database" && !matches!(call.mode.as_deref(), Some("RO" | "RW")))
        {
            return Err(failure(400, "Bad Request", "invalid_input", "Invalid database call", Some(id)));
        }
        let bindings = if route == "create_database" { &self.config.create_database } else { &self.config.open_database };
        let Some(binding) = bindings.iter().find(|b| b.authority_ref == call.authority_ref
            && b.project == call.project && b.runtime == call.runtime && b.instance_id == call.instance_id
            && b.database == call.database && b.storage_id == call.storage_id && b.target == call.target
            && b.operation == call.operation && b.mode == call.mode && b.original_component == call.original_component
            && caller == Some(b.caller.as_str())
            && bearer.is_some_and(|token| crate::admission::equal(token.as_bytes(), b.bearer.as_bytes()))) else {
            return Err(failure(403, "Forbidden", "database_grant_denied", "Database grant denied", Some(id)));
        };
        Ok((call, binding.clone()))
    }
}

