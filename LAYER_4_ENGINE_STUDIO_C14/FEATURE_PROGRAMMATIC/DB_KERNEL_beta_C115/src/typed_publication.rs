mod atom_basis;
mod audit;
mod facts;
mod graph_chunks;
mod lifecycle;
mod rebuild;
mod storage;

pub(crate) use storage::ExpandedLimits;

use crate::{
    State, atom_capture,
    atom_capture::startup::{Selection, StatusDomains},
    database::Result,
    publication::{self, Startup},
};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{
    collections::HashMap,
    path::Path,
    sync::atomic::Ordering,
    time::{Duration, Instant},
};
use uuid::Uuid;

#[derive(Default, Clone, Copy, PartialEq, Eq)]
pub(crate) enum Profile {
    #[default]
    Native,
    ReducedFixture,
    DeclaredContentFixture,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Binding {
    kernel: String,
    socket: std::path::PathBuf,
    pub(crate) selection: Selection,
    pub(crate) model_pin: (String, String, String),
    structure_sha256: String,
    #[serde(skip)]
    pub(crate) profile: Profile,
    realization_options: Option<serde_json::Map<String, Value>>,
    pub(crate) status_domains: StatusDomains,
}

impl Binding {
    pub(crate) fn check(&mut self, instance: &str, socket: &Path) -> Result<()> {
        let root = atom_capture::startup::capture_root(&self.model_pin.0)?;
        self.selection
            .check_binding(instance, root, &self.model_pin.0)?;
        self.status_domains.normalize()?;
        if self.kernel != "C115"
            || self.socket != socket
            || self.selection.structure_snapshot.is_none()
            || [&self.model_pin.1, &self.model_pin.2, &self.structure_sha256]
                .iter()
                .any(|digest| !atom_capture::valid_digest(digest))
        {
            return Err("Invalid C115 Runtime publication binding".into());
        }
        Ok(())
    }

    fn capture_binding(&self) -> Value {
        json!({
            "root":self.selection.root,
            "control_root":self.selection.control_relative,
            "manifest_path":self.manifest_path(),
            "manifest_sha256":self.selection.manifest_sha256,
            "project_prefix":self.selection.project_prefix
        })
    }

    pub(crate) fn socket_directory(&self) -> &Path {
        self.socket.parent().unwrap()
    }

    fn manifest_path(&self) -> &str {
        // Selection checked the path relationship during launch.
        self.selection
            .manifest_path
            .strip_prefix(&self.selection.root)
            .unwrap()
            .to_str()
            .unwrap()
    }

    pub(crate) fn source_path(&self, path: &str) -> bool {
        let path = Path::new(path);
        let control = &self.selection.control_relative;
        (path.starts_with(control) && !path.starts_with(control.join("000_ANECHOIC_framework")))
            || path == Path::new(self.manifest_path())
            || (path.components().count() == 1 && goal_filename(path.to_str().unwrap_or_default()))
    }
}

fn goal_filename(path: &str) -> bool {
    let Some((id, name)) = path.split_once("-SPEC-PROJECT_GOAL--") else {
        return false;
    };
    let Some((prefix, number)) = id.split_once("-S-") else {
        return false;
    };
    !prefix.is_empty()
        && prefix.bytes().all(|c| c.is_ascii_uppercase())
        && !number.is_empty()
        && number.bytes().all(|c| c.is_ascii_digit())
        && name
            .strip_suffix(".md")
            .is_some_and(|slug| !slug.is_empty())
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub(crate) enum Operation {
    Startup,
    Atom,
    Rebuild,
    Audit,
}

impl Operation {
    pub(crate) fn grant(self) -> &'static str {
        match self {
            Self::Startup => "startup_publication",
            Self::Atom => "atom_publication",
            Self::Rebuild => "rebuild_publication",
            Self::Audit => "atom_audit_publication",
        }
    }
}

#[derive(Clone, Copy)]
pub(crate) enum Action {
    Stage,
    Seal,
    Commit,
    Discard,
}

impl Action {
    fn name(self) -> &'static str {
        match self {
            Self::Stage => "stage",
            Self::Seal => "seal",
            Self::Commit => "commit",
            Self::Discard => "discard",
        }
    }
}

pub(crate) fn route(path: &str) -> Option<(Operation, Action)> {
    let (route, action) = path.rsplit_once('/')?;
    let operation = match route {
        "/database/startup-publication" => Operation::Startup,
        "/database/atom-publication" => Operation::Atom,
        "/database/rebuild-publication" => Operation::Rebuild,
        "/database/atom-audit-publication" => Operation::Audit,
        _ => return None,
    };
    let action = match action {
        "stage" => Action::Stage,
        "seal" => Action::Seal,
        "commit" => Action::Commit,
        "discard" => Action::Discard,
        _ => return None,
    };
    Some((operation, action))
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Key {
    instance_id: String,
    generation: String,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Stage {
    instance_id: String,
    generation: String,
    ordinal: usize,
    payload: Vec<u8>,
    allowance: Option<rebuild::Allowance>,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Seal<T> {
    instance_id: String,
    generation: String,
    part_count: usize,
    byte_count: Option<u64>,
    stream_sha256: Option<String>,
    #[serde(default)]
    fact_prefix: bool,
    submission: T,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct StartupSubmission {
    capture: Startup,
    catalog: lifecycle::Catalog,
}

enum Sealed {
    Startup(Box<StartupSubmission>),
    Atom(atom_basis::Submission),
    Rebuild(rebuild::Submission),
    Audit(audit::Submission),
}

struct Upload {
    operation: Operation,
    expanded: Option<rebuild::ExpandedBasis>,
    storage: storage::Storage,
    sealed: Option<(Sealed, bool)>,
    activity: Instant,
}

#[derive(Default)]
pub(crate) struct Uploads(HashMap<Uuid, Upload>, audit::Jobs);

const UPLOAD_IDLE: Duration = Duration::from_secs(15 * 60);

pub(crate) fn start_expiry(state: &std::sync::Arc<State>) {
    if state.expanded_all.is_none() {
        return;
    }
    let state = std::sync::Arc::downgrade(state);
    std::thread::spawn(move || {
        loop {
            std::thread::sleep(Duration::from_secs(60));
            let Some(state) = state.upgrade() else {
                break;
            };
            if let Ok(mut uploads) = state.uploads.try_lock() {
                uploads.0.retain(|_, upload| {
                    upload.expanded.is_none() || upload.activity.elapsed() < UPLOAD_IDLE
                });
            };
        }
    });
}

pub(crate) const MAX_STAGE_REQUEST: usize = 5 * storage::MAX_PART_BYTES + 1024;

pub(crate) type Reply = (u16, Value);

pub(crate) fn failure(status: u16, code: &str, message: &str) -> Reply {
    (status, json!({"error":{"code":code,"message":message}}))
}

pub(crate) fn unavailable() -> Reply {
    failure(503, "workbench_unavailable", "Workbench unavailable")
}

fn invalid() -> Reply {
    failure(400, "value_error", "Invalid typed publication request")
}

fn denied() -> Reply {
    failure(403, "database_grant_denied", "Database grant denied")
}

fn stale(reason: &str) -> Reply {
    failure(409, "stale_projection_basis", reason)
}

fn phase() -> Reply {
    failure(
        409,
        "publication_state_conflict",
        "Upload is unavailable for this phase",
    )
}

fn result(generation: Uuid, status: &str) -> Reply {
    (
        200,
        json!({"result":{"generation":generation.to_string(),"status":status}}),
    )
}

fn key(state: &State, instance: &str, raw: &str) -> std::result::Result<Uuid, Reply> {
    if instance != state.instance {
        return Err(denied());
    }
    let generation = Uuid::parse_str(raw).map_err(|_| invalid())?;
    if generation.is_nil() || generation.to_string() != raw {
        return Err(invalid());
    }
    Ok(generation)
}

pub(crate) fn handle(
    state: &State,
    binding: &Binding,
    operation: Operation,
    action: Action,
    body: &[u8],
) -> Reply {
    let mut uploads = match state.uploads.lock() {
        Ok(uploads) => uploads,
        Err(poisoned) => {
            drop(poisoned);
            let reply = unavailable();
            if let Some(event) = crate::diagnostic::publication(
                operation.grant(),
                action.name(),
                None,
                &reply,
                &Default::default(),
            ) {
                crate::diagnostic::emit(&event);
            }
            return reply;
        }
    };
    let mut generation = None;
    let mut trace = crate::database::TransactionTrace::default();
    let reply = run_action(
        state,
        binding,
        operation,
        action,
        body,
        &mut uploads,
        &mut generation,
        &mut trace,
    );
    if reply.is_err()
        && matches!(action, Action::Seal)
        && let Ok(value) = serde_json::from_slice::<Value>(body)
        && (matches!(operation, Operation::Rebuild | Operation::Audit)
            || value.get("byte_count").is_some()
            || value.get("stream_sha256").is_some())
        && let (Some(instance), Some(raw)) =
            (value["instance_id"].as_str(), value["generation"].as_str())
        && let Ok(id) = key(state, instance, raw)
        && uploads
            .0
            .get(&id)
            .is_some_and(|upload| upload.operation == operation && upload.sealed.is_none())
    {
        uploads.0.remove(&id);
    }
    let reply = reply.unwrap_or_else(|reply| reply);
    drop(uploads);
    if let Some(event) =
        crate::diagnostic::publication(operation.grant(), action.name(), generation, &reply, &trace)
    {
        crate::diagnostic::emit(&event);
    }
    reply
}

fn stage_upload(
    state: &State,
    binding: &Binding,
    operation: Operation,
    request: Stage,
    uploads: &mut Uploads,
    generation: &mut Option<Uuid>,
) -> std::result::Result<Reply, Reply> {
    let id = key(state, &request.instance_id, &request.generation)?;
    *generation = Some(id);
    if request.allowance.is_some() && (operation != Operation::Rebuild || request.ordinal != 0) {
        return Err(invalid());
    }

    let payload_valid = (1..=storage::MAX_PART_BYTES).contains(&request.payload.len());
    // An expanded upload reserves the whole approved shared envelope. Only
    // ordinary bytes count against the ordinary pool, including after discard.
    let expanded_active = uploads.0.values().any(|upload| upload.expanded.is_some());
    let ordinary_bytes: u64 = uploads
        .0
        .values()
        .filter(|upload| upload.expanded.is_none())
        .map(|upload| upload.storage.bytes)
        .sum();
    if let Some(upload) = uploads.0.get(&id) {
        if upload.operation != operation {
            return Err(denied());
        }
        if upload.sealed.is_some() {
            return Err(phase());
        }
        if request.ordinal == 0
            && request.allowance.as_ref() != upload.expanded.as_ref().map(|pin| &pin.request)
        {
            return Err(phase());
        }
    } else {
        if !payload_valid || request.ordinal >= storage::MAX_PARTS {
            return Err(invalid());
        }
        if request.ordinal != 0 || uploads.0.len() >= 4 {
            return Err(phase());
        }
        if expanded_active || (request.allowance.is_some() && ordinary_bytes != 0) {
            return Err(phase());
        }
        let expanded = request
            .allowance
            .map(|allowance| {
                rebuild::admit_expanded(state, binding, allowance).map_err(publication_error)
            })
            .transpose()?;
        uploads.0.insert(
            id,
            Upload {
                operation,
                expanded,
                storage: storage::Storage::create(binding.socket_directory())
                    .map_err(publication_error)?,
                sealed: None,
                activity: Instant::now(),
            },
        );
    }

    let entry = uploads.0.get_mut(&id).unwrap();
    let (part_limit, budget) = match &entry.expanded {
        Some(pin) => (
            pin.limits.max_parts(),
            pin.limits.max_bytes.saturating_sub(entry.storage.bytes),
        ),
        None => (
            storage::MAX_PARTS as u64,
            if expanded_active {
                0
            } else {
                storage::PROJECT_BYTES.saturating_sub(ordinary_bytes)
            },
        ),
    };
    if !payload_valid || request.ordinal as u64 >= part_limit {
        if entry.expanded.is_some() {
            uploads.0.remove(&id);
        }
        return Err(invalid());
    }
    if entry.expanded.is_some()
        && request.ordinal == entry.storage.part_count()
        && request.payload.len() as u64 > budget
    {
        uploads.0.remove(&id);
        return Err(invalid());
    }
    match entry
        .storage
        .stage(request.ordinal, &request.payload, budget)
    {
        Ok(true) => {
            entry.activity = Instant::now();
            Ok(result(id, "staged"))
        }
        Ok(false) => Err(phase()),
        Err(error) => {
            uploads.0.remove(&id);
            Err(publication_error(error))
        }
    }
}

fn run_action(
    state: &State,
    binding: &Binding,
    operation: Operation,
    action: Action,
    body: &[u8],
    uploads: &mut Uploads,
    generation: &mut Option<Uuid>,
    trace: &mut crate::database::TransactionTrace,
) -> std::result::Result<Reply, Reply> {
    uploads
        .0
        .retain(|_, upload| upload.activity.elapsed() < UPLOAD_IDLE);
    if !matches!(action, Action::Discard) {
        let awaiting = state.await_startup.load(Ordering::Acquire);
        if operation != Operation::Startup && awaiting {
            return Err(unavailable());
        }
        if operation == Operation::Startup && !awaiting {
            return Err(phase());
        }
    }

    match action {
        Action::Stage => stage_upload(
            state,
            binding,
            operation,
            serde_json::from_slice(body).map_err(|_| invalid())?,
            uploads,
            generation,
        ),
        Action::Seal => {
            let (id, count, bytes, digest, fact_prefix, submission) = match operation {
                Operation::Startup => {
                    let req: Seal<StartupSubmission> =
                        serde_json::from_slice(body).map_err(|_| invalid())?;
                    let id = key(state, &req.instance_id, &req.generation)?;
                    *generation = Some(id);
                    let capture = &req.submission.capture;
                    if capture.instance_id != req.instance_id
                        || capture.model_pin != binding.model_pin
                        || capture.selection.as_ref() != Some(&binding.selection)
                    {
                        return Err(denied());
                    }
                    (
                        id,
                        req.part_count,
                        req.byte_count,
                        req.stream_sha256,
                        req.fact_prefix,
                        Sealed::Startup(Box::new(req.submission)),
                    )
                }
                Operation::Atom => {
                    let req: Seal<atom_basis::Submission> =
                        serde_json::from_slice(body).map_err(|_| invalid())?;
                    let id = key(state, &req.instance_id, &req.generation)?;
                    *generation = Some(id);
                    state
                        .read_snapshot(|conn| atom_basis::check(conn, binding, &req.submission))
                        .map_err(publication_error)?;
                    (
                        id,
                        req.part_count,
                        req.byte_count,
                        req.stream_sha256,
                        req.fact_prefix,
                        Sealed::Atom(req.submission),
                    )
                }
                Operation::Rebuild => {
                    let req: Seal<rebuild::Submission> =
                        serde_json::from_slice(body).map_err(|_| invalid())?;
                    let id = key(state, &req.instance_id, &req.generation)?;
                    *generation = Some(id);
                    state
                        .read_snapshot(|conn| {
                            rebuild::check(conn, binding, &req.submission)?;
                            Ok(())
                        })
                        .map_err(publication_error)?;
                    if req.part_count == 0 && !uploads.0.contains_key(&id) && uploads.0.len() < 4 {
                        uploads.0.insert(
                            id,
                            Upload {
                                operation,
                                expanded: None,
                                storage: storage::Storage::create(
                                    binding.socket.parent().ok_or_else(unavailable)?,
                                )
                                .map_err(publication_error)?,
                                sealed: None,
                                activity: Instant::now(),
                            },
                        );
                    }
                    (
                        id,
                        req.part_count,
                        req.byte_count,
                        req.stream_sha256,
                        req.fact_prefix,
                        Sealed::Rebuild(req.submission),
                    )
                }
                Operation::Audit => {
                    let req: Seal<audit::Submission> =
                        serde_json::from_slice(body).map_err(|_| invalid())?;
                    let id = key(state, &req.instance_id, &req.generation)?;
                    *generation = Some(id);
                    if !req.fact_prefix || req.part_count == 0 {
                        return Err(invalid());
                    }
                    state
                        .read_snapshot(|conn| audit::check(conn, &uploads.1, &req.submission))
                        .map_err(publication_error)?;
                    (
                        id,
                        req.part_count,
                        req.byte_count,
                        req.stream_sha256,
                        true,
                        Sealed::Audit(req.submission),
                    )
                }
            };
            let entry = active_upload(uploads, id, operation)?;
            if entry.sealed.is_some() {
                return Err(phase());
            }
            if !entry.storage.check(
                count,
                bytes,
                digest.as_deref(),
                !fact_prefix && !matches!(operation, Operation::Rebuild | Operation::Audit),
            ) {
                uploads.0.remove(&id);
                return Err(invalid());
            }
            if let Sealed::Rebuild(submission) = &submission {
                if let Some(pin) = &entry.expanded {
                    pin.check_seal(submission, fact_prefix)
                        .map_err(publication_error)?;
                }
                rebuild::validate_frames(
                    binding,
                    submission,
                    entry.storage.reader().map_err(publication_error)?,
                    rebuild::Wire {
                        fact_prefix,
                        expanded: entry.expanded.as_ref().map(|pin| pin.limits),
                    },
                )
                .map_err(publication_error)?;
            }
            entry.sealed = Some((submission, fact_prefix));
            entry.activity = Instant::now();
            Ok(result(id, "sealed"))
        }
        Action::Discard | Action::Commit => {
            let req: Key = serde_json::from_slice(body).map_err(|_| invalid())?;
            let id = key(state, &req.instance_id, &req.generation)?;
            *generation = Some(id);
            let entry = active_upload(uploads, id, operation)?;
            if matches!(action, Action::Discard) {
                uploads.0.remove(&id);
                return Ok(result(id, "discarded"));
            }
            if entry.sealed.is_none() {
                return Err(phase());
            }
            let entry = uploads.0.remove(&id).unwrap();
            let generation = id.to_string();
            let mut storage = entry.storage;
            let (submission, fact_prefix) = entry.sealed.unwrap();
            let submission = match submission {
                Sealed::Rebuild(submission) => {
                    return commit_rebuild(
                        state,
                        binding,
                        &generation,
                        submission,
                        storage.into_reader().map_err(publication_error)?,
                        rebuild::Wire {
                            fact_prefix,
                            expanded: entry.expanded.as_ref().map(|pin| pin.limits),
                        },
                        trace,
                    );
                }
                Sealed::Audit(submission) => {
                    let stream = storage.into_reader().map_err(publication_error)?;
                    let conn = state.writer.lock().map_err(|_| unavailable())?;
                    let (job_id, receipt) = conn
                        .transaction(|| {
                            reserve_commit(&conn, &generation, operation)?;
                            audit::publish(
                                &conn,
                                &uploads.1,
                                binding,
                                &submission,
                                stream,
                                fact_prefix,
                            )
                        })
                        .map_err(publication_error)?;
                    uploads.1.complete(job_id);
                    return Ok((200, json!({"result":receipt})));
                }
                source => source,
            };
            let mut workspace =
                if binding.profile != Profile::ReducedFixture && operation == Operation::Atom {
                    Some(state.workspaces.lock().map_err(|_| unavailable())?)
                } else {
                    None
                };
            let _publication = state.publication.write().map_err(|_| unavailable())?;
            // A scope with source events can also be an ordinary pending
            // Atom refresh. Only the sealed watcher facts open Run admission.
            let overlap = binding.profile == Profile::Native
                && matches!(&submission, Sealed::Atom(atom) if atom.mirrors_watcher())
                && fact_prefix
                && storage
                    .reader()
                    .and_then(facts::Facts::watcher_prefix)
                    .unwrap_or(false);
            let mut run_fence = if overlap {
                None
            } else {
                Some(state.unsaved_run.write().map_err(|_| unavailable())?)
            };
            let conn = state.writer.lock().map_err(|_| unavailable())?;
            let scope = match &submission {
                Sealed::Atom(submission) if !submission.paths.is_empty() => {
                    submission.paths.clone()
                }
                _ => vec![".".to_owned()],
            };
            let scope_error = |error| {
                let (status, mut body) = publication_error(error);
                body["error"]["generation"] = json!(generation);
                body["error"]["scope"] = json!(scope);
                (status, body)
            };
            let before = overlap
                .then(|| crate::results::membership(state))
                .transpose()
                .map_err(|_| unavailable())?;

            let mut stage = || {
                let stream = storage.reader()?;
                let (facts, stream) = facts::Facts::read(stream, fact_prefix, Some(&conn))?;
                if operation == Operation::Startup {
                    check_retained_checkpoint(&conn)?;
                }
                reserve_commit(&conn, &generation, operation)?;
                match &submission {
                    Sealed::Startup(submission) => {
                        facts.check(binding, facts::Phase::Startup)?;
                        let catalog_generation =
                            lifecycle::publish(&conn, binding, &submission.catalog)?;
                        publication::seed_startup_capture(
                            &conn,
                            &generation,
                            &state.instance,
                            &submission.capture,
                            stream,
                            Some(binding),
                        )?;
                        let basis = atom_basis::read_pins(&conn)?;
                        if basis.catalog_generation != catalog_generation {
                            return Err("Committed lifecycle generation differs".into());
                        }
                        facts.apply_observations(&conn)?;
                        facts.apply_audit(&conn, binding, &scope)?;
                        match binding.profile {
                            Profile::Native => atom_capture::admit_revision_role(&conn)?,
                            Profile::DeclaredContentFixture => {
                                audit::record_source(&conn, basis.atom_epoch, &scope)?
                            }
                            Profile::ReducedFixture => {}
                        }
                        Ok((basis, None))
                    }
                    Sealed::Atom(submission) => {
                        facts.check(
                            binding,
                            facts::Phase::Atom {
                                watcher: submission.mirrors_watcher(),
                            },
                        )?;
                        facts.check_watcher_batch(submission)?;
                        facts.apply_observations(&conn)?;
                        let pins =
                            atom_basis::publish(&conn, binding, &generation, submission, stream)?;
                        facts.apply_audit(&conn, binding, &scope)?;
                        if binding.profile == Profile::DeclaredContentFixture {
                            audit::record_source(&conn, pins.atom_epoch, &scope)?;
                        }
                        let refresh = workspace.is_some().then(|| {
                            if facts.has_watcher() {
                                crate::results::Refresh::AtomsWithWatcher
                            } else {
                                crate::results::Refresh::Atoms
                            }
                        });
                        Ok((pins, refresh))
                    }
                    Sealed::Rebuild(_) | Sealed::Audit(_) => unreachable!(),
                }
            };
            conn.begin().map_err(publication_error)?;
            let mut staged = stage();
            if let Some(before) = before
                && staged.is_ok()
            {
                // Run only needs this fence, a reader, and the Result registry. No
                // reader or registry guard is held while closing Run admission.
                let Ok(fence) = state.unsaved_run.write() else {
                    let _ = conn.rollback_observed(trace);
                    return Err(unavailable());
                };
                run_fence = Some(fence);
                let Ok(after) = crate::results::membership(state) else {
                    let _ = conn.rollback_observed(trace);
                    return Err(unavailable());
                };
                if before != after {
                    // The writer snapshot cannot see a Result table created
                    // after BEGIN. Replay the same sealed generation once.
                    conn.rollback_observed(trace).map_err(scope_error)?;
                    conn.begin().map_err(scope_error)?;
                    staged = stage();
                }
            }
            let staged = staged.and_then(|(basis, refresh)| {
                let refresh = match refresh {
                    Some(scope) => crate::results::stage_refresh(state, &conn, scope)?,
                    None => Vec::new(),
                };
                Ok((basis, refresh))
            });
            // Both publication guards must outlive COMMIT and registry install.
            let _run_fence = run_fence;
            let mut registry = if workspace.is_some() {
                match state.results.lock() {
                    Ok(registry) => Some(registry),
                    Err(_) => {
                        let _ = conn.finish_observed::<()>(
                            Err("Result registry unavailable".into()),
                            trace,
                        );
                        return Err(unavailable());
                    }
                }
            } else {
                None
            };
            match conn.finish_observed(staged, trace) {
                Ok((basis, refresh)) => {
                    if let (Some(registry), Some(workspace)) = (&mut registry, &mut workspace) {
                        crate::results::install_refresh(state, registry, workspace, refresh, true);
                    }
                    if operation == Operation::Startup {
                        state.await_startup.store(false, Ordering::Release);
                    }
                    Ok((
                        200,
                        json!({"result":{"accepted":true,"generation":generation,
                        "catalog_generation":basis.catalog_generation,"atom_epoch":basis.atom_epoch}}),
                    ))
                }
                Err(error) => Err(scope_error(error)),
            }
        }
    }
}

fn commit_rebuild(
    state: &State,
    binding: &Binding,
    generation: &str,
    submission: rebuild::Submission,
    stream: impl std::io::BufRead,
    wire: rebuild::Wire,
    trace: &mut crate::database::TransactionTrace,
) -> std::result::Result<Reply, Reply> {
    let mut workspace = state.workspaces.lock().map_err(|_| unavailable())?;
    let _publication = state.publication.write().map_err(|_| unavailable())?;
    let _unsaved = state.unsaved_run.write().map_err(|_| unavailable())?;
    if submission.rebuilds_query_log() {
        let _log = state.run_log.write().map_err(|_| unavailable())?;
        if !crate::flush_query_attempts(&state.log_tx) {
            return Err(unavailable());
        }
    }
    let conn = state.writer.lock().map_err(|_| unavailable())?;
    conn.begin().map_err(publication_error)?;
    let staged = (|| {
        reserve_commit(&conn, generation, Operation::Rebuild)?;
        rebuild::publish(state, &conn, binding, generation, submission, stream, wire)
    })();
    #[cfg(test)]
    if staged.is_ok()
        && let Some((entered, release)) = state.pause.lock().unwrap().take()
    {
        entered.send(()).unwrap();
        release.recv().unwrap();
    }
    let Ok(mut registry) = state.results.lock() else {
        let _ = conn.finish_observed::<()>(Err("Result registry unavailable".into()), trace);
        return Err(unavailable());
    };
    let (target, staged) = conn
        .finish_observed(staged, trace)
        .map_err(publication_error)?;
    let ids = crate::results::install_refresh(state, &mut registry, &mut workspace, staged, false);
    Ok((
        200,
        json!({"result":{"status":"ready","target":target,"result_ids":ids}}),
    ))
}

#[derive(Debug)]
struct CommittedUpload;

impl std::fmt::Display for CommittedUpload {
    fn fmt(&self, formatter: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        formatter.write_str("Publication generation already committed")
    }
}
impl std::error::Error for CommittedUpload {}

fn check_retained_checkpoint(conn: &crate::Connection) -> Result<()> {
    let rows = conn.read_in_transaction(
        "SELECT table_name FROM information_schema.tables
         WHERE table_catalog=current_database() AND table_schema='ops'
           AND table_name IN ('source_generations', 'c115_publication_commits')
         ORDER BY table_name",
    )?;
    if rows == vec![vec![json!("source_generations")]] {
        return Err("Retained checkpoint has no admitted C115 publication binding".into());
    }
    Ok(())
}

fn reserve_commit(conn: &crate::Connection, generation: &str, operation: Operation) -> Result<()> {
    conn.exec(
        "CREATE SCHEMA IF NOT EXISTS ops;
        CREATE TABLE IF NOT EXISTS ops.c115_publication_commits (
           generation UUID PRIMARY KEY, operation VARCHAR NOT NULL)",
    )?;
    if !conn.read_params_in_transaction(
        "SELECT generation::VARCHAR FROM ops.c115_publication_commits WHERE generation = ?::UUID",
        &[json!(generation)],
    )?.is_empty() {
        return Err(Box::new(CommittedUpload));
    }
    conn.execute_write(
        "INSERT INTO ops.c115_publication_commits VALUES (?::UUID, ?)",
        &[json!(generation), json!(operation.grant())],
    )
}

fn publication_error(error: Box<dyn std::error::Error + Send + Sync>) -> Reply {
    if error.is::<atom_capture::delta::Stale>() {
        return stale(&error.to_string());
    }
    if error.is::<CommittedUpload>() {
        return phase();
    }
    failure(400, "value_error", &error.to_string())
}

fn active_upload(
    uploads: &mut Uploads,
    id: Uuid,
    operation: Operation,
) -> std::result::Result<&mut Upload, Reply> {
    let upload = uploads.0.get_mut(&id).ok_or_else(phase)?;
    if upload.operation != operation {
        return Err(denied());
    }
    Ok(upload)
}

pub(crate) use atom_basis::basis;
pub(crate) use lifecycle::{catalog, find_atom_path};
pub(crate) use rebuild::basis as rebuild_basis;

pub(crate) use audit::basis as audit_basis;
