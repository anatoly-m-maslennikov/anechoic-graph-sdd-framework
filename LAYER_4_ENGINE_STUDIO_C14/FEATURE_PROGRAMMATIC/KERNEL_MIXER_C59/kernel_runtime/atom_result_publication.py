"""Publish watched Atom facts and their retained dependent results."""

from pathlib import PurePosixPath

from ..audit_tables import TABLES as AUDIT_TABLES
from ..native_projection import project_native_delta

ATOM_RESULT_INPUTS = {
    "atoms",
    "relations",
    "native_references",
    "components",
    "component_seeds",
    "scope_units",
    "anechoic",
    "component_metrics",
    "package_audit",
    "atom_carriers",
    "source_generations",
    "ingestion_issues_atoms",
    "runtime_diagnostics",
    "reference",
    "native_exact_refs",
    "native_frontier",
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
} | set(AUDIT_TABLES)


def _projection_paths(previous, capture):
    before = {
        row["source_path"]: row["_source_sha256"] for row in previous.atoms
    }
    after = {
        row["source_path"]: row["_source_sha256"] for row in capture.atoms
    }
    return {
        PurePosixPath(path)
        for path in before.keys() | after.keys()
        if before.get(path) != after.get(path)
    }


def publish_atom_capture(owner, store, capture, selection, options):
    incremental, archive = options["incremental"], options["archive"]
    previous = owner._capture
    scope = {
        "previous": previous if incremental else None,
        "coverage": options["coverage"],
        "generation": options["generation"],
        "archive": archive,
        "pending_archives": owner._archive_pending
        if incremental and not archive
        else (),
    }
    staged = {}
    watcher = options.get("watcher")

    def refresh_results():
        if watcher is not None:
            owner._stage_watcher_entry(store, watcher)
        tables = ATOM_RESULT_INPUTS | (
            {"change_log"} if watcher is not None else set()
        )
        staged.update(store.prepare_result_rebuild(tables=tables))

    def finish(graph):
        owner._stage_atom_capture(store, capture, selection, **scope)
        refresh_results()

    def publish_dependents(graph):
        owner._publish_realization_metadata(store, capture)

    try:
        if capture == previous and selection == owner._projection_selection:
            with store._lock, owner._transaction(store):
                finish(None)
        elif (
            selection != owner._projection_selection
            or not project_native_delta(
                store,
                capture,
                paths=_projection_paths(previous, capture),
                relation_types=owner._inputs.relation_types,
                inverses=owner._inputs.inverses,
                component_ids=owner._component_ids(),
                selection=selection,
                before_commit=publish_dependents,
                stage_source=finish,
            )
        ):
            capture = owner._project(
                store,
                capture=capture,
                selection=selection,
                stage_scope=scope,
                after_stage=refresh_results,
                record_failure=False,
            )
        if staged:
            replaced = store.commit_result_rebuild(staged, preserve_ids=True)
            owner._workspaces.replace_result_ids(replaced)
    except Exception as error:
        owner._record_atom_failure(store, capture, error)
        raise
    owner._projection_selection = selection
    if archive or not incremental:
        owner._archive_pending = ()
    return capture
