"""Native query projection rebuild operations."""

from __future__ import annotations

import re
import sys
from contextlib import nullcontext
from typing import Any

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_basis__pub import (
    capture_request,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    require_capture_binding,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_types import (
    AtomDiscoveryError,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    StaleProjectionBasis,
)

from .. import boundary_tables, realization_projection
from ..audit_tables import TABLES as AUDIT_TABLES
from ..audit_tables import create_tables
from ..import_cache import clear_import_sources
from ..import_tables import remove_imports
from ..kernel_model.audit_ingest.audit_ingest__shared import audit_storage
from ..query_store import QueryStore
from ..spec_trace import remove_native_traces
from ..watcher_change_log import mirror_change_log
from .atom_result_publication import ATOM_RESULT_INPUTS

ATOM_TABLES = frozenset(
    {
        "atoms",
        "relations",
        "native_references",
        "components",
        "component_seeds",
        audit_storage.SCHEMA_ISSUES,
    }
)
REALIZATION_TABLES = frozenset(
    {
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
        *boundary_tables.BOUNDARY_TABLES,
    }
)
IMPORT_CACHE_TABLES = frozenset(
    f"_anechoic_import_cache.{name}"
    for name in ("sources", "sites", "version")
)
REALIZATION_TARGET = "realization_graph"
REALIZATION_TARGETS = REALIZATION_TABLES | IMPORT_CACHE_TABLES
REALIZATION_RESULT_INPUTS = REALIZATION_TARGETS | {
    "anechoic",
    "realization_sources",
    "realization_files",
    "realization_bindings",
    "realization_binding_generation",
    "realization_source_generation",
    "ingestion_issues_realization",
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
}
FORCE_PARSE_TARGETS = IMPORT_CACHE_TABLES | {"all", REALIZATION_TARGET}
QUERY_LOG_TABLES = {"query_log", "query_log_records"}
RESULT_SELECTOR = r"(?:workbench_results\.)?(?:query_)?[a-f0-9]{32}"
OBSERVATION_TABLES = frozenset(
    {"change_log", "query_log", "live_runs", "runtime_diagnostics"}
)
QUERY_TABLES = (
    ATOM_TABLES
    | REALIZATION_TABLES
    | OBSERVATION_TABLES
    | frozenset(AUDIT_TABLES)
    | {"work_journal", "ops.work_journal"}
    | QueryStore.public_roles
)
OTHER_AUDIT_TABLES = tuple(
    table for table in AUDIT_TABLES if table != audit_storage.SCHEMA_ISSUES
)


class NativeQueryRebuild:
    def _rebuild_observations(
        self, store: QueryStore, target: str, query_attempts
    ) -> None:
        connection = store._connection
        if target in ("all", "change_log"):
            owner = getattr(self, "_watcher_batches", None)
            if owner is None:
                mirror_change_log(
                    connection,
                    self._change_log,
                    initialize=True,
                    in_transaction=True,
                )
            else:
                rows = owner.verified_rows()
                owner.note_mirror()
                self._change_log.mirror_rows(
                    connection,
                    rows,
                    replace=True,
                    in_transaction=True,
                )
        if target in ("all", "query_log"):
            connection.execute("DELETE FROM ops.query_log_records")
            store.record_query_attempts(query_attempts)
        if target in ("all", "live_runs"):
            connection.execute("DELETE FROM ops.live_runs")
            if store._live_runs:
                connection.executemany(
                    "INSERT INTO ops.live_runs VALUES (?, ?, ?, ?)",
                    store._live_runs,
                )
        if target in ("all", "runtime_diagnostics"):
            connection.execute("DELETE FROM ops.runtime_observations")
            if store._diagnostic_rows:
                connection.executemany(
                    "INSERT INTO ops.runtime_observations VALUES (?, ?, ?, ?, ?, ?, ?)",
                    store._diagnostic_rows,
                )
        if target == "all":
            create_tables(connection, OTHER_AUDIT_TABLES)
        elif target in OTHER_AUDIT_TABLES:
            create_tables(connection, (target,))

    def _rebuild_scope(
        self, store: QueryStore, target: str
    ) -> tuple[str, str, set[str] | None]:
        if not isinstance(target, str):
            raise ValueError(
                "Workbench rebuild target must be a table name or all"
            )
        table = {
            "mrt.components": "components",
            "mrt.component_seeds": "component_seeds",
            "biz.component_metrics": "component_metrics",
            "int.package_audit": "package_audit",
            "mrt.packages": "package_audit",
            "mrt.atom_graph_relations": "relations",
            "mrt.atom_references": "native_references",
            "mrt.realization_edges": "import_edges",
            "mrt.boundary_declarations": "boundary_declarations",
            "mrt.issues_packages": "package_audit",
            "mrt.issues_realization": "package_audit",
            "mrt.atoms": "atoms",
            "mrt.tickets": "atoms",
            "mrt.issues_atoms": audit_storage.DUPLICATE_REVISION_ISSUES,
            "int.atom_reference_lookup": "internal.native_exact_refs",
            "ops.atom_projection_checkpoint": "internal.native_frontier",
            "int.realization_import_sites": "_anechoic_import_cache.sites",
            "ops.realization_scan_cache_version": "_anechoic_import_cache.version",
            "int.spec_bind_entries": "implementation_rmedo",
            "ops.change_log": "change_log",
            "ops.live_runs": "live_runs",
            "ops.query_log": "query_log",
            "ops.query_log_records": "query_log_records",
            "ops.runtime_observations": "runtime_diagnostics",
        }.get(target, target.removeprefix("main."))
        if table == "all":
            return table, "all", None
        if table == "workbench_results":
            return table, "results", None
        if re.fullmatch(RESULT_SELECTOR, table):
            return table, "result", None
        atom_tables = ATOM_TABLES | {
            "scope_units",
            "internal.reference",
            "internal.native_exact_refs",
            "internal.native_frontier",
        }
        atom_tables |= {
            f"internal.{name[1:-1]}"
            for name in store._projection.graph.tables.values()
        }
        if table in atom_tables:
            return (
                table,
                "atoms",
                atom_tables | ATOM_RESULT_INPUTS,
            )
        if table == REALIZATION_TARGET or table in REALIZATION_TARGETS:
            if self._realization_options is None:
                raise ValueError("Realization Graph is disabled")
            return (
                table,
                "realization",
                set(REALIZATION_RESULT_INPUTS),
            )
        if table in QUERY_LOG_TABLES:
            return "query_log", "observation", QUERY_LOG_TABLES
        if table in OBSERVATION_TABLES or table in AUDIT_TABLES:
            aliases = {
                "runtime_diagnostics": {"runtime_observations"},
                audit_storage.DUPLICATE_REVISION_ISSUES: {"issues_atoms"},
            }
            return table, "observation", {table} | aliases.get(table, set())
        raise ValueError(f"Unknown Workbench rebuild target: {target!r}")

    def rebuild_basis(self, target, *, selection=None):
        store = self._owner()
        table, scope, _ = self._rebuild_scope(store, target)
        current = selection or self._projection_selection
        self._admit_projection_selection(current)
        capture = (
            capture_request(current, self._inputs.status_domains)
            if scope in ("all", "atoms")
            else None
        )
        graph = (
            realization_projection.graph_command(
                self.selection,
                self._realization_options,
                lambda: realization_projection.source_basis(store),
                lambda: realization_projection.hash_basis(store),
                force_parse=table in FORCE_PARSE_TARGETS,
                defer_analysis=bool(
                    self._inputs.model_generation
                    and self.selection.structure_snapshot
                ),
            )
            if scope in ("all", "realization")
            and self._realization_options is not None
            else None
        )
        return {
            "atom_epoch": self._capture_epoch,
            "graph_epoch": self._realization_epoch,
            "capture": capture,
            "graph": graph,
        }

    def publish_rebuild(self, submission, graph, capture, *, generation=None):
        with self._interface_lock:
            if (
                submission.atom_epoch != self._capture_epoch
                or submission.graph_epoch != self._realization_epoch
            ):
                raise StaleProjectionBasis(
                    "Rebuild publication basis has changed"
                )
            store = self._owner()
            _, scope, _ = self._rebuild_scope(store, submission.target)
            selection = submission.selection or self._projection_selection
            self._admit_projection_selection(selection)
            if (capture is not None) != (scope in ("all", "atoms")):
                raise ValueError("Unexpected Atom facts for rebuild scope")
            if (graph is not None) != (
                scope in ("all", "realization")
                and self._realization_options is not None
            ):
                raise ValueError("Unexpected Graph facts for rebuild scope")
            if isinstance(capture, AtomDiscoveryError):
                self._record_atom_failure(store, None, capture)
                raise capture
            if capture is not None:
                if capture.deferred_archives is not None:
                    raise ValueError(
                        "Atom rebuild requires a complete capture"
                    )
                require_capture_binding(
                    capture, selection, self._inputs.status_domains
                )
            prepared = (
                realization_projection.prepared_graph(
                    realization_projection.source_basis(store),
                    self._received_graph(store, graph),
                    generation=generation,
                )
                if graph is not None
                else None
            )
            replaced = self._rebuild(
                submission.target,
                selection,
                prepared_facts=(capture, prepared),
                generation=generation,
            )
            if prepared is not None:
                self._realization_epoch += 1
            return self._rebuild_receipt(submission.target, replaced)

    def rebuild(self, target: str, *, selection=None) -> dict[str, Any]:
        """Rebuild the selected projection and its dependent tables."""
        with self._interface_lock:
            if selection is not None:
                self._admit_projection_selection(selection)
            try:
                replaced = self._rebuild(target, selection)
            except Exception as error:
                print(
                    f"Workbench rebuild failed for {target!r}: {error}",
                    file=sys.stderr,
                )
                raise
            return self._rebuild_receipt(target, replaced)

    @staticmethod
    def _rebuild_receipt(target, replaced):
        return {
            "status": "ready",
            "target": target,
            "result_ids": {
                old: item["query_id"] for old, item in replaced.items()
            },
        }

    def _rebuild(
        self,
        target: str,
        selection=None,
        *,
        prepared_facts=None,
        generation=None,
    ) -> dict[str, dict[str, Any]]:
        store = self._owner()
        table, scope, dependent_inputs = self._rebuild_scope(store, target)
        capture, prepared = prepared_facts or (None, None)
        if (
            prepared_facts is None
            and scope in ("all", "realization")
            and self._realization_options is not None
        ):
            prepared = self._prepare_realization(
                store, force_parse=table in FORCE_PARSE_TARGETS
            )
        observations = (
            self._query_log.snapshot()
            if table in ("all", "query_log")
            else nullcontext([])
        )

        def publish(query_attempts):
            staged = {}

            def rebuild_projections(graph, capture):
                self._rebuild_projection(
                    store,
                    graph,
                    capture,
                    table,
                    scope,
                    prepared,
                    query_attempts,
                )

            def rebuild_dependents():
                staged.update(
                    store.prepare_result_rebuild(
                        table if scope == "result" else None,
                        tables=dependent_inputs,
                    )
                )

            if scope in ("all", "atoms"):
                self._retain_capture(
                    self._project(
                        store,
                        before_commit=rebuild_projections,
                        after_stage=rebuild_dependents,
                        capture=capture,
                        read_only=True,
                        publish_lifecycle=scope == "all",
                        stage_scope={"generation": generation},
                        selection=selection,
                    )
                )
            else:
                with self._transaction(store):
                    rebuild_projections(store._projection.graph, self._capture)
                    rebuild_dependents()
            replaced = store.commit_result_rebuild(staged)
            self._workspaces.replace_result_ids(replaced)
            return replaced

        with observations as query_attempts, store._lock:
            result = store._result_sessions.publish(
                lambda: publish(query_attempts)
            )
        if prepared is not None:
            self._schedule_analysis()
        return result

    def _rebuild_projection(
        self, store, graph, capture, table, scope, prepared, query_attempts
    ) -> None:
        bindings = None
        if prepared is not None:
            bindings = realization_projection.publish(
                store,
                graph,
                prepared,
                selection=self.selection,
                model_pin=self._inputs.model_generation,
            )
        elif scope == "all":
            remove_imports(
                store._connection,
                graph,
                mark_graph_changed=store.mark_graph_registration_changed,
            )
            clear_import_sources(store._connection)
            remove_native_traces(store._connection)
        self._rebuild_observations(store, table, query_attempts)
        if scope == "atoms":
            create_tables(store._connection, OTHER_AUDIT_TABLES)
        if scope in ("all", "atoms", "realization"):
            self._publish_realization_metadata(store, capture, bindings)
