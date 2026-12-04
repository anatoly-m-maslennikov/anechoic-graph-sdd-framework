use super::{
    Binding, ExpandedLimits, Profile, Reply, audit, denied,
    facts::{Facts, Phase},
    graph_chunks::{self, GraphChunks},
    invalid, publication_error, storage,
};
use crate::{
    State,
    atom_capture::{self, delta::Stale},
    database::{Connection, Result},
    publication,
    results::{self, Refresh},
};
use serde::Deserialize;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::io::BufRead;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Request {
    instance_id: String,
    target: String,
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
pub(super) struct Submission {
    basis: Value,
}

impl Submission {
    pub(super) fn rebuilds_query_log(&self) -> bool {
        matches!(
            self.basis["resolved_target"].as_str(),
            Some("all" | "query_log")
        )
    }
}

pub(super) struct Scope<'a> {
    target: &'a str,
    kind: Kind,
}

#[derive(Clone, Copy, PartialEq, Eq)]
enum Kind {
    All,
    Atoms,
    Realization,
    Observation,
    Result,
    Results,
}

impl Scope<'_> {
    fn atom(&self) -> bool {
        matches!(self.kind, Kind::All | Kind::Atoms)
    }

    fn graph(&self, binding: &Binding) -> bool {
        binding.realization_options.is_some() && matches!(self.kind, Kind::All | Kind::Realization)
    }

    fn refresh(&self) -> Refresh<'_> {
        match self.kind {
            Kind::All | Kind::Results => Refresh::All,
            Kind::Atoms => Refresh::Atoms,
            Kind::Realization => Refresh::Graph,
            Kind::Observation => Refresh::Observation(match self.target {
                "query_log" => &["query_log", "query_log_records"],
                "runtime_diagnostics" => &["runtime_diagnostics", "runtime_observations"],
                "atom_duplicate_revision_issues" => {
                    &["atom_duplicate_revision_issues", "issues_atoms"]
                }
                _ => std::slice::from_ref(&self.target),
            }),
            Kind::Result => Refresh::One(results::selector(self.target).unwrap()),
        }
    }
}

fn resolve<'a>(conn: &Connection, binding: &Binding, requested: &'a str) -> Result<Scope<'a>> {
    let target = match requested {
        "mrt.components" => "components",
        "mrt.component_seeds" => "component_seeds",
        "biz.component_metrics" => "component_metrics",
        "int.package_audit" | "mrt.packages" | "mrt.issues_packages" | "mrt.issues_realization" => {
            "package_audit"
        }
        "mrt.atom_graph_relations" => "relations",
        "mrt.atom_references" => "native_references",
        "mrt.realization_edges" => "import_edges",
        "mrt.boundary_declarations" => "boundary_declarations",
        "mrt.atoms" | "mrt.tickets" => "atoms",
        "mrt.issues_atoms" => "atom_duplicate_revision_issues",
        "int.atom_reference_lookup" => "internal.native_exact_refs",
        "ops.atom_projection_checkpoint" => "internal.native_frontier",
        "int.realization_import_sites" => "_anechoic_import_cache.sites",
        "ops.realization_scan_cache_version" => "_anechoic_import_cache.version",
        "int.spec_bind_entries" => "implementation_rmedo",
        "ops.change_log" => "change_log",
        "ops.live_runs" => "live_runs",
        "ops.query_log" => "query_log",
        "ops.query_log_records" => "query_log_records",
        "ops.runtime_observations" => "runtime_diagnostics",
        _ => requested.strip_prefix("main.").unwrap_or(requested),
    };
    let (target, kind) = match target {
        "all" => (target, Kind::All),
        "workbench_results" => (target, Kind::Results),
        t if results::selector(t).is_some() => (target, Kind::Result),
        t if publication::atom_target(t) || native_edge(conn, t)? => (target, Kind::Atoms),
        t if publication::graph_target(t) => {
            if binding.realization_options.is_none() {
                return Err("Realization Graph is disabled".into());
            }
            (target, Kind::Realization)
        }
        "query_log" | "query_log_records" => ("query_log", Kind::Observation),
        "change_log"
        | "live_runs"
        | "runtime_diagnostics"
        | "atom_parse_issues"
        | "atom_declared_carrier_issues"
        | "atom_physical_carrier_issues"
        | "atom_duplicate_revision_issues" => (target, Kind::Observation),
        _ => return Err(format!("Unknown Workbench rebuild target: {requested:?}").into()),
    };
    Ok(Scope { target, kind })
}

fn native_edge(conn: &Connection, target: &str) -> Result<bool> {
    let Some(table) = target.strip_prefix("internal.edge_") else {
        return Ok(false);
    };
    if table.is_empty() || !table.bytes().all(|byte| byte.is_ascii_digit()) {
        return Ok(false);
    }
    Ok(!conn
        .read_params_in_transaction(
            "SELECT 1 FROM information_schema.tables WHERE table_catalog=current_database()
         AND table_schema='internal' AND table_name=?",
            &[json!(format!("edge_{table}"))],
        )?
        .is_empty())
}

fn witness(
    conn: &Connection,
    binding: &Binding,
    requested: &str,
    scope: &Scope<'_>,
) -> Result<Value> {
    let pins = super::atom_basis::read_pins(conn)?;
    Ok(json!({
        "target":requested,
        "resolved_target":scope.target,
        "scope":match scope.kind {
            Kind::All => "all",
            Kind::Atoms => "atoms",
            Kind::Realization => "realization",
            Kind::Observation => "observation",
            Kind::Result => "result",
            Kind::Results => "results",
        },
        "endpoint":binding.socket,
        "kernel":binding.kernel,
        "caller":"C45",
        "selection":binding.selection,
        "model_pin":binding.model_pin,
        "structure_sha256":binding.structure_sha256,
        "catalog_generation":pins.catalog_generation,
        "atom_epoch":pins.atom_epoch,
        "graph_epoch":pins.graph_epoch,
        "has_capture":scope.atom(),
        "has_graph":scope.graph(binding),
    }))
}

#[derive(Deserialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub(super) struct Allowance {
    target: String,
    basis_sha256: String,
}

pub(super) struct ExpandedBasis {
    pub(super) request: Allowance,
    pub(super) limits: ExpandedLimits,
    basis: Value,
}

#[derive(Clone, Copy)]
pub(super) struct Wire {
    pub(super) fact_prefix: bool,
    pub(super) expanded: Option<ExpandedLimits>,
}

fn expanded_scope(binding: &Binding, scope: &Scope<'_>) -> bool {
    binding.profile == Profile::Native && scope.kind == Kind::All && scope.graph(binding)
}

#[cfg(test)]
mod expanded_scope_tests {
    use super::*;

    #[test]
    fn only_native_graph_enabled_all_is_expanded() {
        let mut binding: Binding = serde_json::from_value(json!({
            "kernel":"C115", "socket":"/project/socket",
            "selection":{
                "root":"/project", "control_root":"/project/_control", "control_relative":"_control",
                "instance_id":"instance", "project_name":"Example", "project_prefix":"AN",
                "manifest_path":"/project/_control/manifest.md", "manifest_ref":"AN-S-1@1",
                "manifest_sha256":"a".repeat(64), "host_root":null, "structure_snapshot":"/project/structure.json"
            },
            "model_pin":["/project/model", "b".repeat(64), "c".repeat(64)],
            "structure_sha256":"d".repeat(64), "realization_options":{},
            "status_domains":{"C":["active"],"P":["active"],"S":["active"],"T":["active"]}
        })).unwrap();
        let all = Scope {
            target: "all",
            kind: Kind::All,
        };
        assert!(expanded_scope(&binding, &all));
        for kind in [
            Kind::Atoms,
            Kind::Realization,
            Kind::Observation,
            Kind::Result,
            Kind::Results,
        ] {
            assert!(!expanded_scope(
                &binding,
                &Scope {
                    target: "other",
                    kind
                }
            ));
        }
        binding.realization_options = None;
        assert!(!expanded_scope(&binding, &all));
        binding.realization_options = Some(Default::default());
        binding.profile = Profile::ReducedFixture;
        assert!(!expanded_scope(&binding, &all));
        binding.profile = Profile::DeclaredContentFixture;
        assert!(!expanded_scope(&binding, &all));
    }
}

fn basis_sha256(basis: &Value) -> Result<String> {
    Ok(format!("{:x}", Sha256::digest(serde_json::to_vec(basis)?)))
}

pub(super) fn admit_expanded(
    state: &State,
    binding: &Binding,
    request: Allowance,
) -> Result<ExpandedBasis> {
    let limits = state
        .expanded_all
        .filter(|limits| limits.is_expansion())
        .ok_or("Expanded rebuild allowance is unavailable")?;
    state.read_snapshot(|conn| {
        let scope = resolve(conn, binding, &request.target)?;
        if !expanded_scope(binding, &scope) {
            return Err("Expanded uploads require a native Graph-enabled all rebuild".into());
        }
        let basis = witness(conn, binding, &request.target, &scope)?;
        if request.basis_sha256 != basis_sha256(&basis)? {
            return Err(Box::new(Stale("Rebuild publication basis has changed")));
        }
        Ok(ExpandedBasis {
            request,
            limits,
            basis,
        })
    })
}

impl ExpandedBasis {
    pub(super) fn check_seal(&self, submission: &Submission, fact_prefix: bool) -> Result<()> {
        if !fact_prefix {
            return Err("Expanded rebuild requires a publication facts prefix".into());
        }
        if self.basis != submission.basis {
            return Err(Box::new(Stale(
                "Expanded rebuild differs from its admitted basis",
            )));
        }
        Ok(())
    }
}

pub(crate) fn basis(state: &State, binding: &Binding, body: &[u8]) -> Reply {
    let Ok(request) = serde_json::from_slice::<Request>(body) else {
        return invalid();
    };
    if request.instance_id != state.instance {
        return denied();
    }
    state.read_snapshot(|conn| {
        let scope = resolve(conn, binding, &request.target)?;
        let capture = scope.atom().then(|| json!({
            "operation":"capture", "binding":binding.capture_binding(), "domains":binding.status_domains,
        }));
        let graph = if scope.graph(binding) {
            Some(graph_basis(conn, binding, &scope)?)
        } else {
            None
        };
        let basis = witness(conn, binding, &request.target, &scope)?;
        let mut result = json!({"basis":basis, "capture":capture, "graph":graph});
        if let Some(limits) = state.expanded_all.filter(|limits| limits.is_expansion())
            && expanded_scope(binding, &scope)
        {
            result["upload_allowance"] = json!({
                "basis_sha256":basis_sha256(&basis)?,
                "max_bytes":limits.max_bytes,
                "max_parts":limits.max_parts(),
                "part_bytes":storage::MAX_PART_BYTES,
                "graph_encoding":graph_chunks::ENCODING,
            });
        }
        Ok((200, json!({"result":result})))
    }).unwrap_or_else(publication_error)
}

fn graph_basis(conn: &Connection, binding: &Binding, scope: &Scope<'_>) -> Result<Value> {
    let mut previous = serde_json::Map::new();
    let mut hashes = serde_json::Map::new();
    let mut missing_hash = false;
    for mut row in crate::realization_capture::source_basis(conn)? {
        let source: Value = serde_json::from_str(
            row.pop()
                .as_ref()
                .and_then(Value::as_str)
                .ok_or("Invalid committed Realization source")?,
        )?;
        let hash = row.pop().ok_or("Missing committed Realization digest")?;
        let path = row[0]
            .as_str()
            .ok_or("Invalid committed Realization path")?;
        if hash.is_null() {
            missing_hash |= source["status"] != "read_error";
        } else {
            hashes.insert(path.to_owned(), hash);
        }
        previous.insert(path.to_owned(), source);
    }
    let force_parse = missing_hash
        || matches!(scope.target, "all" | "realization_graph")
        || scope.target.starts_with("_anechoic_import_cache.");
    Ok(json!({
        "operation":"prepare", "control_root":binding.selection.root.join(&binding.selection.control_relative),
        "structure_snapshot":binding.selection.structure_snapshot,
        "options":binding.realization_options, "previous":previous, "previous_hashes":hashes,
        "changes":null, "force_parse":force_parse, "rebuild":false, "include_measurements":true,
        "defer_analysis":false, "include_capture":true,
    }))
}

pub(super) fn check<'a>(
    conn: &Connection,
    binding: &Binding,
    submission: &'a Submission,
) -> Result<Scope<'a>> {
    let target = submission.basis["target"]
        .as_str()
        .ok_or("Missing rebuild target")?;
    let scope = resolve(conn, binding, target)?;
    let current = witness(conn, binding, target, &scope)?;
    if current != submission.basis {
        return Err(Box::new(Stale("Rebuild publication basis has changed")));
    }
    Ok(scope)
}

pub(super) fn validate_frames(
    binding: &Binding,
    submission: &Submission,
    stream: impl BufRead,
    wire: Wire,
) -> Result<()> {
    let (facts, mut stream) = Facts::read(stream, wire.fact_prefix, None)?;
    facts.check(binding, phase(submission))?;
    if let Some(limits) = wire.expanded {
        publication::read_fragmented_graph(std::io::BufReader::new(GraphChunks::new(
            &mut stream,
            limits.decoded_graph_bytes,
        )))?;
    } else if submission.basis["has_graph"] == true {
        let frame = atom_capture::frames::read(&mut stream)
            .next()
            .ok_or("Missing Graph frame")??;
        // Failure frames have the same scope and must reach the commit error path.
        publication::check_graph_frame(&frame)?;
    }
    let mut frames = atom_capture::frames::read(stream);
    if submission.basis["has_capture"] == true {
        let frame = frames.next().ok_or("Missing Atom capture header")??;
        let value: Value = serde_json::from_slice(&frame)?;
        if value[0] != "discovery_error"
            && atom_capture::startup::StatusDomains::from_header(&frame)?.as_ref()
                != Some(&binding.status_domains)
        {
            return Err("Atom capture differs from admitted Status domains".into());
        }
    } else if frames.next().is_some() {
        return Err("Unexpected source frames for rebuild scope".into());
    }
    Ok(())
}

pub(super) fn publish(
    state: &State,
    conn: &Connection,
    binding: &Binding,
    generation: &str,
    submission: Submission,
    stream: impl BufRead,
    wire: Wire,
) -> Result<(String, results::StagedRefresh)> {
    let scope = check(conn, binding, &submission)?;
    if wire.expanded.is_some() && !expanded_scope(binding, &scope) {
        return Err(Box::new(Stale(
            "Expanded rebuild is no longer Graph-enabled all",
        )));
    }
    let (facts, mut stream) = Facts::read(stream, wire.fact_prefix, scope.atom().then_some(conn))?;
    facts.check(binding, phase(&submission))?;
    let graph = if let Some(limits) = wire.expanded {
        Some(publication::read_fragmented_graph(
            std::io::BufReader::new(GraphChunks::new(&mut stream, limits.decoded_graph_bytes)),
        )?)
    } else if scope.graph(binding) {
        let frame = atom_capture::frames::read(&mut stream)
            .next()
            .ok_or("Missing Graph frame")??;
        Some(publication::read_graph(&frame)?)
    } else {
        None
    };
    let mut frames = atom_capture::frames::read(stream);
    if scope.atom() {
        atom_capture::publish(
            conn,
            &binding.model_pin.0,
            frames.by_ref(),
            atom_capture::CaptureMode::AdmittedComplete(binding),
        )?;
        atom_capture::full_receipts(conn, generation)?;
    }
    if frames.next().is_some() {
        return Err("Unexpected source frames for rebuild scope".into());
    }
    if let Some(graph) = graph {
        publication::write_graph(conn, generation, &state.instance, &graph)?;
    } else if scope.kind == Kind::All {
        publication::clear_graph(conn)?;
    }
    if matches!(scope.kind, Kind::Atoms | Kind::All) {
        conn.exec(include_str!("rebuild_audit.sql"))?;
        reset_observation(conn, "atom_duplicate_revision_issues")?;
    }
    facts.apply_observations(conn)?;
    if matches!(scope.kind, Kind::All) {
        reset_observation(conn, "query_log")?;
        reset_observation(conn, "change_log")?;
    } else if scope.kind == Kind::Observation {
        reset_observation(conn, scope.target)?;
    }
    conn.execute_write(
        "UPDATE ops.c115_rebuild_basis SET atom_epoch = atom_epoch + ?, graph_epoch = graph_epoch + ?",
        &[json!(u64::from(scope.atom())), json!(u64::from(scope.graph(binding)))],
    )?;
    facts.apply_audit(conn, binding, &[".".to_owned()])?;
    if binding.profile == Profile::DeclaredContentFixture && scope.atom() {
        audit::record_source(
            conn,
            super::atom_basis::read_pins(conn)?.atom_epoch,
            &[".".to_owned()],
        )?;
    }
    Ok((
        submission.basis["target"].as_str().unwrap().to_owned(),
        results::stage_refresh(state, conn, scope.refresh())?,
    ))
}

fn reset_observation(conn: &Connection, target: &str) -> Result<()> {
    match target {
        "query_log" => return conn.exec(
            "DELETE FROM main.query_log_records WHERE \"at\" <= current_timestamp - INTERVAL 48 HOURS"),
        "change_log" => return conn.exec(
            "DELETE FROM ops.change_log WHERE observed_at < current_timestamp - INTERVAL 48 HOURS"),
        _ => {}
    }
    if let Some(table) = match target {
        "atom_parse_issues" => Some("main.atom_parse_issues"),
        "atom_declared_carrier_issues" => Some("main.atom_declared_carrier_issues"),
        "atom_physical_carrier_issues" => Some("main.atom_physical_carrier_issues"),
        "atom_duplicate_revision_issues" => Some(atom_capture::revision_role(conn)?),
        _ => None,
    } {
        return conn.exec(&format!("DELETE FROM {table}"));
    }
    // C115 writes observations directly to their committed store.
    Ok(())
}

fn phase(submission: &Submission) -> Phase<'_> {
    let basis = &submission.basis;
    Phase::Rebuild(match basis["scope"].as_str() {
        Some("atoms") => "atoms",
        _ => basis["resolved_target"].as_str().unwrap_or_default(),
    })
}
