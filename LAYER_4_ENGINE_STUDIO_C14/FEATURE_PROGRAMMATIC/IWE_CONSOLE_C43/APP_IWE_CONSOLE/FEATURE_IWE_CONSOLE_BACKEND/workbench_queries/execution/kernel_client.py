"""Call the Kernel that owns the selected Project's database."""

import json
import logging
import os
import subprocess
import sys
import threading
from contextlib import closing, contextmanager, nullcontext, suppress
from dataclasses import replace
from functools import partial
from hashlib import sha256
from pathlib import Path
from secrets import token_urlsafe
from socket import socketpair
from tempfile import TemporaryDirectory
from time import sleep
from uuid import uuid4

import httpx2
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility import (
    KernelRead,
)
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility import (
    KernelWrite,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.journal.journal__shared import (
    journal_storage,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.manifest_pin__pub import (
    NativeManifestChanged,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    realization_options,
    select_project,
    with_storage_defaults,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_basis__pub import (
    capture_request,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.watch.watch__shared import (
    changed_project_directories,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.MANIFEST_RUNTIME_C62.MANIFEST_RUNTIME_C62__shared import (
    run_manifest_runtime,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.MANIFEST_RUNTIME_C62.model_host_CS2.model_host_CS2__shared import (
    reviewed_native_model,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.ORCHESTRATOR_C66.ORCHESTRATOR_C66__shared import (
    Orchestrator,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.capture_staging__shared import (
    discard_capture,
    prepare_capture_staging,
    seal_capture,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    ATOM_PUBLICATION_PATH,
    DATABASE_OPERATIONS,
    DATABASE_PATH,
    FORMAL_PUBLICATION_PATH,
    FormalJobBasis,
    FormalPublication,
    GRAPH_PUBLICATION_PATH,
    GraphPublication,
    HEALTH_PATH,
    KERNEL_PROCESS_MODULE,
    LIFECYCLE_REQUEST_PATH,
    PROJECT_SELECTION,
    REBUILD_PUBLICATION_PATH,
    STARTUP_PUBLICATION_PATH,
    AtomBasisRequest,
    AtomPublication,
    CurrentWatcherAtomAttempt,
    CurrentWatcherAtomProof,
    KernelBinding,
    QueryExecutionError,
    StaleProjectionBasis,
    StartupPublication,
    WatcherBatch,
    WatcherBatchAck,
    WatcherBatchReply,
    WorkbenchUnavailableError,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    ExplicitBlockingRuntimeFailure,
)

from .formal_host import FormalHost
from .lifecycle_publication import complete_lifecycle
from .project_events import (
    _send_events,
    manifest_updated,
    partition_source_events,
    relay_source_events,
    resolve_changed_project,
)
from .rust_events import RustEvents, relay_rust_events
from .source_dispatch import SourceProviders
from ._generation_storage import finish_generation
from .selected_publication import (
    SelectedPublication,
    WatcherCommitUnconfirmed,
    pin_selected_schema_mode,
    selected_kernel,
)

_LOG = logging.getLogger(__name__)
_ACTIVATION_LOG = logging.getLogger("anechoic.workbench.generation")


def _configure_activation_log():
    """Bind the owner's bounded INFO receipts to its stderr channel."""
    if not _ACTIVATION_LOG.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter("%(levelname)s %(name)s %(message)s")
        )
        _ACTIVATION_LOG.addHandler(handler)
    level = logging.getLevelNamesMapping().get(
        os.environ.get("ANECHOIC_LOG_LEVEL", "INFO").upper(), logging.INFO
    )
    _ACTIVATION_LOG.setLevel(level)
    _ACTIVATION_LOG.propagate = False


_OPERATIONS = frozenset(DATABASE_OPERATIONS) - {
    "atom_basis",
    "graph_basis",
    "rebuild_basis",
    "status",
    "source_events",
}


class SelectedStartupUnexposed(WorkbenchUnavailableError):
    """Selected startup failed before its owner could receive any dispatch."""


class _CaptureStage:
    def __init__(self, generation):
        self.generation = generation
        self.dispatched = False
        self.refused = False
        self.confirmed = False

    def may_discard(self):
        return not self.dispatched or self.refused or self.confirmed


def _capture_reply_confirmed(path, submission, result):
    if not isinstance(result, dict):
        return False
    if path == STARTUP_PUBLICATION_PATH:
        return result == {"accepted": True}
    if path in {ATOM_PUBLICATION_PATH, GRAPH_PUBLICATION_PATH}:
        epoch = getattr(submission, "epoch", None)
        accepted_epoch = result.get("epoch")
        return (
            set(result) == {"accepted", "epoch"}
            and result["accepted"] is True
            and type(epoch) is int
            and type(accepted_epoch) is int
            and (
                accepted_epoch == epoch + 1
                or (path == GRAPH_PUBLICATION_PATH and accepted_epoch == epoch)
            )
        )
    if path == REBUILD_PUBLICATION_PATH:
        ids = result.get("result_ids")
        return (
            set(result) == {"status", "target", "result_ids"}
            and result["status"] == "ready"
            and result["target"] == submission.target
            and isinstance(ids, dict)
            and all(
                isinstance(key, str) and isinstance(value, str)
                for key, value in ids.items()
            )
        )
    return False


class KernelClient:
    typed_publication = False

    def __init__(
        self,
        selection,
        process,
        http,
        database_socket,
        sql_writer,
        orchestrator,
        snapshot,
        source,
        *,
        publication=None,
        selected_launch=None,
        generation_build=False,
    ):
        _configure_activation_log()
        self._generation_build = generation_build
        self._query_router = None
        self._query_owner = None
        self._query_process = None
        self._query_launch_id = None
        self.selection = selection
        self._process, self._bootstrap = process
        self._http = http
        self._source = source
        self._publication = publication
        self._selected_launch = selected_launch
        self.typed_publication = publication is not None
        self.lifecycle_catalog_grant = (
            publication.lifecycle_catalog_grant if publication else None
        )
        self.database_socket = database_socket
        self.sql_writer = sql_writer
        self._orchestrator = orchestrator
        self.lifecycle_snapshot = snapshot
        self._interface_lock = threading.RLock()
        self._pending_atom_events = {}
        self._atom_reconcile_pending = False
        self._atom_publication_failed = False
        self._source_coverage_failed = False
        self._rust_batch = None
        self._watcher_atom_attempt = None
        self._watcher_atom_pending = None
        self._watcher_next_sequence = 1
        self._selected_watcher = None
        self._archive_complete = bool(
            publication is not None
            and getattr(publication, "archive_complete", False)
        )
        self._archive_failed = False
        self._formal_host = None

    @property
    def available(self):
        return self._process.poll() is None and (
            self._query_process is None or self._query_process.poll() is None
        )

    @property
    def source_coverage_ready(self):
        orchestrator = getattr(self, "_orchestrator", None)
        return not self._source_coverage_failed and (
            orchestrator is None or orchestrator.formal_rebuilds_ready
        )

    def mark_source_coverage_failed(self):
        self._source_coverage_failed = True

    @property
    def committed_launch_id(self):
        if self._query_router is not None:
            return self._query_launch_id
        return (
            self._publication.committed_launch_id
            if self.typed_publication
            else None
        )

    @property
    def pid(self):
        return self._process.pid

    def start(self, binding: KernelBinding, model, *, current_selection=None):
        self._admitted = binding.selection
        self._model_pin = binding.model_pin
        self._current_selection = current_selection
        self._model = model
        if self.typed_publication:
            if self._selected_launch is not None:
                self._publication.catalog_check = self._check_selected_manifest
            self._publication.start(self._source, self._process)
            return
        self._watcher_owner_epoch = str(uuid4())
        binding = binding.model_copy(
            update={"watcher_owner_epoch": self._watcher_owner_epoch}
        )
        self._bootstrap.sendall(binding.model_dump_json().encode() + b"\n")
        self._await_kernel(ready=False)
        prepare_capture_staging(self.sql_writer)
        capture = capture_request(
            current_selection or binding.selection, binding.status_domains
        )
        basis = self.write_request("startup_graph_basis")
        if basis["defer_archives"] and not self._generation_build:
            capture["defer_archives"] = []
        submission = StartupPublication(
            instance_id=self.selection.instance_id,
            model_pin=self._model_pin,
            selection=current_selection,
        )
        result = self._publish_capture(
            STARTUP_PUBLICATION_PATH,
            submission,
            capture=capture,
            graph=basis["graph"],
            graph_after_atoms=True,
        )
        if result != {"accepted": True}:
            raise WorkbenchUnavailableError("Startup facts were not published")
        self._await_kernel(ready=True)

    def attach_formal_rebuilds(self, rebuild):
        """Use the released Project-bound Kernel read lease for the DB Watcher."""
        self._await_kernel(ready=True)
        reader = KernelRead(
            self.database_socket,
            self.selection.instance_id,
        )
        self._orchestrator.attach_formal_reader(reader, rebuild)

    def wait_formal_ready(self, previous, timeout=None):
        """Return the committed Project and catalog generation after previous."""
        return self._formal_host.wait_ready(previous, timeout)

    def publish_formal_rebuild(
        self, job, binding, model, *, graph=None, realization_generation=None
    ):
        """Publish a prepared candidate and adopt only the committed receipt."""
        selection = binding.selection
        if selection.instance_id != self.selection.instance_id:
            raise ValueError("Formal rebuild belongs to another Project")
        if (graph is None) != (binding.realization_options is None):
            raise ValueError("Formal rebuild requires its Realization input")
        submission = FormalPublication(
            instance_id=selection.instance_id,
            model_pin=self._model_pin,
            job=FormalJobBasis(
                project=job.project,
                rebuilder=job.rebuilder,
                scope=job.scope,
                digest=job.digest,
                basis=job.basis,
            ),
            binding=binding,
            realization_generation=realization_generation,
        )
        generation = sha256(
            binding.model_pin[2].encode("ascii")
            + selection.structure_snapshot.read_bytes()
        ).hexdigest()

        with (
            closing(
                SourceProviders(self.selection, selection.structure_snapshot)
            ) as source,
            self._staged_capture(
                submission,
                capture=capture_request(selection, binding.status_domains),
                graph=graph,
                graph_after_atoms=True,
                source=source,
            ) as upload,
            self._interface_lock,
        ):
            try:
                receipt = self._send_capture(FORMAL_PUBLICATION_PATH, upload)
            except (
                httpx2.TransportError,
                StaleProjectionBasis,
                WorkbenchUnavailableError,
            ):
                receipt = self._recover_formal_publication(job)
                if receipt is None:
                    raise
            if (
                receipt.get("instance_id") != selection.instance_id
                or receipt.get("catalog_generation") != generation
            ):
                raise WorkbenchUnavailableError(
                    "Formal publication receipt differs"
                )
            upload.confirmed = True
            self._source.rebind_structure(selection.structure_snapshot)
            self._admitted = selection
            self._current_selection = None
            self._model_pin = binding.model_pin
            self._model = model
            self.lifecycle_snapshot = selection.structure_snapshot
            if self._query_owner is not None:
                self._refresh_query_generation()
            return receipt

    def _refresh_query_generation(self):
        try:
            self._query_owner.refresh()
        except (
            OSError,
            ValueError,
            RuntimeError,
            KeyError,
            TypeError,
        ) as error:
            self.mark_source_coverage_failed()
            raise WorkbenchUnavailableError(
                "Query generation activation failed; explicit recovery required"
            ) from error

    def read_committed_specs(self, job):
        """Page through just the admitted source generation selected for this job."""
        reader = KernelRead(
            self.database_socket,
            self.selection.instance_id,
        )
        if job.project != reader.instance_id:
            raise ValueError("Compiler job belongs to another Project")
        basis = (job.project, *job.basis)
        rows = []
        limit = 24
        query = """
            SELECT instance_id, source_generation, catalog_generation,
                   relative_path, exact_ref, metadata, body, sha256
            FROM int.formal_committed_specs ORDER BY relative_path
        """
        while True:
            page = reader.select(f"{query} LIMIT {limit} OFFSET {len(rows)}")
            for (
                project,
                source,
                catalog,
                path,
                ref,
                header,
                body,
                digest,
            ) in page:
                if (project, source, catalog) != basis:
                    raise StaleProjectionBasis("Compiler source page advanced")
                rows.append(
                    {
                        "source_path": path,
                        "exact_ref": ref,
                        "metadata": json.loads(header),
                        "body": body,
                        "sha256": digest,
                    }
                )
            if len(page) < limit:
                break
        current = reader.select("""
            SELECT instance_id, source_generation, catalog_generation
            FROM int.formal_committed_basis
        """)
        if len(current) != 1 or tuple(current[0]) != basis:
            raise StaleProjectionBasis("Compiler source generation advanced")
        return rows

    def _recover_formal_publication(self, job):
        reader = KernelRead(
            self.database_socket,
            self.selection.instance_id,
        )
        rows = reader.select("""
            SELECT r.project, r.rebuilder, r.scope, r.digest, r.source_generation,
                   r.prior_catalog_generation, r.catalog_generation
            FROM ops.formal_publication_receipts r
            JOIN ontology.applicable_model a ON a.instance_id = r.project
                AND a.id = r.catalog_generation
        """)
        requested = (
            job.project,
            job.rebuilder,
            job.scope,
            job.digest,
            *job.basis,
        )
        for row in rows:
            if tuple(row[:-1]) == requested:
                return {
                    "instance_id": job.project,
                    "catalog_generation": row[-1],
                }
        return None

    def restage_formal_rename(self, receipt):
        """Recapture both scopes through their released Project adapters."""
        plan = receipt.plan
        if plan.project != self.selection.instance_id:
            raise ValueError("Rename receipt belongs to another Project")
        events = [
            {
                "operation": "rename",
                "old_path": plan.source.as_posix(),
                "new_path": plan.destination.as_posix(),
            }
        ]
        with self._interface_lock:
            self._reconcile_atom_events(events)
            if plan.requires_realization:
                self._publish_watched_graph(events, full=True)
            reader = KernelRead(
                self.database_socket,
                self.selection.instance_id,
            )
            query = """
                SELECT instance_id, catalog_generation, source_generation
                FROM int.formal_committed_basis
            """
            rows = reader.select(query)
            if len(rows) != 1:
                raise WorkbenchUnavailableError(
                    "Rename Atom receipt is unavailable"
                )
            project, catalog, source_generation = rows[0]
            if (
                project != plan.project
                or source_generation == receipt.basis[0]
            ):
                raise StaleProjectionBasis("Rename Atom scope did not advance")
            realization = None
            if plan.requires_realization:
                rows = reader.select("""
                    SELECT r.generation::VARCHAR
                    FROM ops.realization_source_generation r
                    JOIN ontology.applicable_model a ON a.instance_id = r.instance_id
                        AND a.manifest_sha256 = r.manifest_sha256 AND a.model_sha256 = r.model_sha256
                    WHERE r.scope = 'realization'
                """)
                if len(rows) != 1:
                    raise WorkbenchUnavailableError(
                        "Rename Realization receipt is unavailable"
                    )
                realization = rows[0][0]
            return (source_generation, catalog), realization

    def _await_kernel(self, *, ready):
        expected = {
            "ready": ready,
            "instance_id": self.selection.instance_id,
            "manifest_sha256": self._admitted.manifest_sha256,
            "pid": self._process.pid,
        }
        while self.available:
            try:
                response = self._http.get(HEALTH_PATH)
            except httpx2.TransportError:
                sleep(0.05)
                continue
            if response.status_code != 200 or response.json() != expected:
                raise RuntimeError(
                    "Kernel reported a different Project binding"
                )
            return
        raise WorkbenchUnavailableError(
            "Kernel did not start; see process diagnostics"
        )

    def __getattr__(self, name):
        if name not in _OPERATIONS:
            raise AttributeError(name)
        return partial(self._request, name)

    def _request(self, operation, *args, **kwargs):
        if self._query_owner is not None and operation == "interface_call":
            if len(args) != 2 or kwargs:
                raise ValueError("Invalid Workbench interface request")
            name, arguments = args
            if name in {"view_run", "view_fetch", "view_check", "view_remove"}:
                return self._generation_workspace(name, arguments)
        if self._query_router is not None and operation in {
            "check",
            "run",
            "page",
        }:
            return self._generation_request(operation, args, kwargs)
        if self.typed_publication:
            return self._publication.workbench_operation(
                operation, args, kwargs
            )
        return self._call(
            "POST",
            DATABASE_PATH,
            json={
                "operation": operation,
                "args": args,
                "kwargs": kwargs,
                "instance_id": self.selection.instance_id,
            },
        )

    def astream_query(self, sql, options):
        """Use one admitted Selected generation for a cancellable Run."""
        if self._query_router is None:
            raise WorkbenchUnavailableError("Query stream is unavailable")
        return self._query_router.astream(sql, options)

    def _generation_request(self, operation, args, kwargs):
        if operation == "run":
            save = kwargs.get("save", False)
            if type(save) is not bool:
                raise ValueError("save must be a boolean")
            name = kwargs.get("name")
            if name is not None and not save:
                raise ValueError("name is only supported when save is true")
            if save:
                return self._saved_generation_run(args, kwargs)
            if name is None:
                kwargs = {
                    key: value
                    for key, value in kwargs.items()
                    if key != "name"
                }
        return self._query_router.operation(operation, args, kwargs)

    def _saved_generation_run(self, args, kwargs):
        if len(args) != 1 or not isinstance(args[0], str):
            raise ValueError("Invalid Run SQL")
        sql = args[0]
        prepared = self.write_request(
            "prepare_generation_saved_query", sql, kwargs.get("name")
        )
        if prepared.get("sql") != sql or set(prepared) != {"sql", "name"}:
            raise WorkbenchUnavailableError("Saved query admission differs")
        options = {
            key: value for key, value in kwargs.items() if key != "name"
        }
        options["save"] = False
        result = self._query_router.operation("run", args, options)
        return self._save_completed_generation_query(
            result, sql, prepared["name"]
        )

    def _save_completed_generation_query(self, result, sql, name):
        try:
            saved = self.write_request("save_generation_query", sql, name)
        except ValueError as error:
            result |= {"outcome": "partial", "save_error": str(error)}
        else:
            if (
                not isinstance(saved.get("saved_query_id"), str)
                or not saved["saved_query_id"]
                or saved.get("kind") != "query"
                or saved.get("sql") != sql
                or not isinstance(saved.get("saved_at"), str)
                or saved.get("name") != name
            ):
                raise WorkbenchUnavailableError(
                    "Saved query outcome is unknown"
                )
            result |= saved
        return result

    def _generation_workspace(self, name, arguments):
        if name == "view_remove":
            removed = self.write_request("remove_generation_view", arguments)
            if removed["prior"] is not None:
                self._query_owner.result_control(removed["prior"], "drop")
            return removed["result"]
        if name == "view_check":
            prepared = self.write_request(
                "prepare_generation_view_check", arguments
            )
            checked = self._query_router.operation(
                "check",
                [prepared["sql"]],
                {"cursor_position": prepared["cursor_position"]},
            )
            return {
                "workspace_id": prepared["workspace_id"],
                "view_id": prepared["view_id"],
            } | checked
        if name == "view_fetch":
            prepared = self.write_request(
                "prepare_generation_view_fetch", arguments
            )
            page = self._query_router.operation(
                "page",
                [prepared["query_id"], prepared["offset"]],
                {
                    key: prepared[key]
                    for key in (
                        "page_size",
                        "preview",
                        "grid",
                        "result_delivery",
                        "result_format",
                    )
                },
            )
            return {
                "workspace_id": prepared["workspace_id"],
                "view_id": prepared["view_id"],
            } | page
        return self._generation_view_run(arguments)

    def _generation_view_run(self, arguments):
        prepared = self.write_request("prepare_generation_view_run", arguments)
        if prepared["prior"] is not None:
            self._query_owner.result_control(prepared["prior"], "drop")
        saved = {}
        result_id = None
        try:
            result = self._query_router.operation(
                "run",
                [prepared["sql"]],
                {
                    "page_size": 1,
                    "preview": prepared["preview"],
                    "result_delivery": "file",
                },
            )
            result_id = result["query_id"]
            self._query_owner.result_control(result_id, "pin")
            metadata = {
                "status": "success",
                "error": None,
                "query_id": result_id,
                "row_count": result["row_count"],
                "column_count": result["column_count"],
            }
            if prepared["save"]:
                original = prepared["current"]["sql"]
                admitted = self.write_request(
                    "prepare_generation_saved_query",
                    original,
                    prepared["arguments"].get("name"),
                )
                saved = self._save_completed_generation_query(
                    {}, original, admitted["name"]
                )
        except WorkbenchUnavailableError:
            raise
        except (QueryExecutionError, ValueError) as error:
            if result_id is not None:
                self._query_owner.result_control(result_id, "drop")
            metadata = {
                "status": "failed",
                "error": str(error),
                "query_id": None,
                "row_count": None,
                "column_count": None,
            }
        try:
            return self.write_request(
                "finish_generation_view_run", prepared, metadata, saved
            )
        except ValueError:
            if metadata["query_id"] is not None:
                self._query_owner.result_control(metadata["query_id"], "drop")
            raise

    def _lifecycle_headers(self):
        return {"Authorization": f"Bearer {self.sql_writer.write_grant}"}

    @contextmanager
    def lifecycle_request(self, name, arguments):
        if self.typed_publication:
            raise WorkbenchUnavailableError(
                "C115 requires direct Atom Lifecycle"
            )
        with self._http.stream(
            "POST",
            LIFECYCLE_REQUEST_PATH,
            json={
                "instance_id": self.selection.instance_id,
                "name": name,
                "arguments": arguments,
            },
            headers=self._lifecycle_headers(),
        ) as response:
            response.raise_for_status()
            lines = iter(response.iter_lines())
            header = json.loads(next(lines, "null"))
            if not isinstance(header, dict) or "result" not in header:
                fault = (
                    header.get("error", {}) if isinstance(header, dict) else {}
                )
                raise WorkbenchUnavailableError(
                    fault.get("message", "Lifecycle request unavailable")
                )
            yield (
                header["result"],
                _lifecycle_records(lines) if header["records"] else None,
            )

    def complete_lifecycle(self, outcome):
        return complete_lifecycle(self, outcome)

    def source_events(
        self,
        batch,
        *,
        atom_source=False,
        reconcile=False,
        coverage_lost=False,
        watcher_batch_id=None,
    ):
        activation = None
        with self._interface_lock:
            if atom_source:
                if self.typed_publication:
                    result = self._selected_source_events(
                        batch, watcher_batch_id, coverage_lost
                    )
                else:
                    result = self._current_source_events(
                        batch, reconcile, coverage_lost, watcher_batch_id
                    )
                    if self._query_owner is not None and (
                        batch or coverage_lost
                    ):
                        generation = self._query_owner.generations[-1]
                        activation = (
                            generation.source_generation,
                            generation.generation_digest,
                        )
            else:
                result = self.write_request("source_events", batch)
        if activation is not None:
            with suppress(Exception):
                _ACTIVATION_LOG.info(
                    "query_generation_activated owner_pid=%s source_generation=%s generation_sha256=%s effective_level=%s handler_count=%s",
                    os.getpid(),
                    *activation,
                    _ACTIVATION_LOG.getEffectiveLevel(),
                    len(_ACTIVATION_LOG.handlers),
                )
        return result

    def _current_source_events(
        self, batch, reconcile, coverage_lost, watcher_batch_id
    ):
        key = (
            json.dumps(batch, sort_keys=True),
            reconcile,
            coverage_lost,
            watcher_batch_id,
        )
        if self._rust_batch is None:
            self._rust_batch = [
                key,
                False,
                False,
                None,
                None,
                False,
                None,
            ]
        else:
            raise WorkbenchUnavailableError(
                "Previous watcher delivery is unresolved"
            )
        atoms, graph = partition_source_events(
            self._current_selection or self._admitted, batch
        )
        analysis_batch = uuid4().hex
        if self.write_request("begin_analysis_batch", analysis_batch) != {
            "batch": analysis_batch
        }:
            raise WorkbenchUnavailableError(
                "Analysis batch admission is unknown"
            )
        if self._watcher_atom_attempt is not None:
            self._recover_current_watcher_atom()
            self._rust_batch[1] = True
        self._publish_current_watcher_atoms(
            batch, watcher_batch_id, coverage_lost, atoms
        )
        self.complete_startup_archive()
        self._confirm_current_watcher_graph(
            graph, coverage_lost, watcher_batch_id
        )
        if batch and not self._rust_batch[5]:
            self.write_request("source_events", batch)
            self._rust_batch[5] = True
        if self._query_owner is not None and (batch or coverage_lost):
            self._refresh_query_generation()
        if self._rust_batch[4] is not None:
            self._ack_current_watcher(self._rust_batch[4])
            self._watcher_next_sequence += 1
        if self.write_request("complete_analysis_batch", analysis_batch) != {
            "batch": analysis_batch
        }:
            raise WorkbenchUnavailableError(
                "Analysis batch completion is unknown"
            )
        self._rust_batch = None
        return

    def _confirm_current_watcher_graph(
        self, graph, coverage_lost, watcher_batch_id
    ):
        if self._rust_batch[2] == "unknown":
            raise WorkbenchUnavailableError(
                "Watcher Graph commit could not be confirmed"
            )
        if not self._rust_batch[2]:
            if graph or coverage_lost:
                confirmation = (
                    {"confirm_commit": True}
                    if watcher_batch_id is not None
                    else {}
                )
                self._publish_watched_graph(
                    graph, full=coverage_lost, **confirmation
                )
            self._rust_batch[2] = True

    def _publish_current_watcher_atoms(
        self, batch, watcher_batch_id, coverage_lost, atoms
    ):
        if not self._rust_batch[1]:
            receipt = None
            if watcher_batch_id is not None and batch:
                receipt = self._admit_current_watcher(
                    batch,
                    watcher_batch_id,
                    needs_atoms=bool(atoms or coverage_lost),
                )
            history = (
                {"watcher_receipt": receipt} if receipt is not None else {}
            )
            if coverage_lost:
                self._reconcile_atom_events(atoms, **history)
            elif atoms:
                self._apply_atom_events(atoms, retry=True, **history)
            elif receipt is not None:
                self._publish_current_watcher_history(receipt)
            self._rust_batch[1] = True

    def _current_watcher_reply(
        self, operation, request, *, instance, manifest, batch
    ):
        response = self.write_request(operation, request)
        try:
            if operation == "watcher_batch_publish":
                if not isinstance(response, dict) or set(response) != {
                    "receipt",
                    "sql_state",
                }:
                    raise ValueError("Invalid watcher SQL publication")
                response = {**response, "delivery_state": "active"}
            answer = WatcherBatchReply.model_validate(response)
        except ValueError as error:
            raise WorkbenchUnavailableError(
                "Invalid Current watcher receipt"
            ) from error
        receipt = answer.receipt
        if (
            receipt.instance_id != instance
            or receipt.manifest_sha256 != manifest
            or receipt.batch_id != batch
            or receipt.owner_epoch != self._watcher_owner_epoch
            or receipt.delivery_sequence != self._watcher_next_sequence
            or answer.delivery_state != "active"
        ):
            raise WorkbenchUnavailableError(
                "Current watcher receipt binding differs"
            )
        return answer

    def _admit_current_watcher(self, events, batch, *, needs_atoms):
        request = self._rust_batch[3]
        if request is None:
            selection = self._current_selection or self._admitted
            request = WatcherBatch(
                instance_id=selection.instance_id,
                manifest_sha256=selection.manifest_sha256,
                batch_id=batch,
                owner_epoch=self._watcher_owner_epoch,
                delivery_sequence=self._watcher_next_sequence,
                events=events,
            ).model_dump(mode="json")
            self._rust_batch[3] = request
        answer = self._current_watcher_admission(request, batch)
        if needs_atoms and answer.sql_state != "uncommitted":
            if answer.sql_state == "unknown":
                self._publish_current_watcher_history(answer.receipt)
            raise WorkbenchUnavailableError(
                "Watcher Atom commit could not be confirmed"
            )
        return answer.receipt

    def _current_watcher_admission(self, request, batch):
        previous = self._rust_batch[4]
        original = self._rust_batch[6]
        rebinding = "receipt" in request
        if rebinding:
            if original is None or (
                request["receipt"] != original.model_dump(mode="json")
                or request["model_pin"] != list(self._model_pin)
            ):
                raise WorkbenchUnavailableError(
                    "Current watcher rebind intent differs"
                )
            instance = original.instance_id
            manifest = request["selection"]["manifest_sha256"]
        else:
            instance = request["instance_id"]
            manifest = request["manifest_sha256"]
        answer = self._current_watcher_reply(
            "watcher_batch_admit",
            request,
            instance=instance,
            manifest=manifest,
            batch=batch,
        )
        if (
            previous is not None
            and answer.receipt != previous
            and (not rebinding or answer.sql_state != "uncommitted")
        ):
            raise WorkbenchUnavailableError(
                "Current watcher receipt changed on retry"
            )
        if original is None:
            self._rust_batch[6] = answer.receipt
        self._rust_batch[4] = answer.receipt
        return answer

    def _publish_current_watcher_history(self, receipt):
        answer = self._current_watcher_reply(
            "watcher_batch_publish",
            {"receipt": receipt.model_dump(mode="json")},
            instance=receipt.instance_id,
            manifest=receipt.manifest_sha256,
            batch=receipt.batch_id,
        )
        if answer.receipt != receipt or answer.sql_state != "committed":
            raise WorkbenchUnavailableError(
                "Watcher history commit could not be confirmed"
            )

    def _ack_current_watcher(self, receipt):
        request = WatcherBatchAck(receipt=receipt, disposition="completed")
        try:
            answer = WatcherBatchAck.model_validate(
                self.write_request(
                    "watcher_batch_ack", request.model_dump(mode="json")
                )
            )
        except ValueError as error:
            raise WorkbenchUnavailableError(
                "Invalid Current watcher acknowledgement"
            ) from error
        if answer != request:
            raise WorkbenchUnavailableError(
                "Current watcher acknowledgement binding differs"
            )

    def _rebind_current_watcher(self, receipt):
        self._refresh_manifest()
        selection = self._current_selection
        original = self._rust_batch[6]
        if (
            original is None
            or receipt != self._rust_batch[4]
            or selection.instance_id != original.instance_id
        ):
            raise WorkbenchUnavailableError("Watcher Project binding changed")
        request = {
            "receipt": original.model_dump(mode="json"),
            "selection": PROJECT_SELECTION.dump_python(selection, mode="json"),
            "model_pin": list(self._model_pin),
        }
        self._rust_batch[3] = request
        answer = self._current_watcher_admission(request, receipt.batch_id)
        if answer.sql_state != "uncommitted":
            raise WorkbenchUnavailableError(
                "Watcher Atom commit could not be confirmed"
            )
        return answer.receipt

    def _selected_source_events(self, batch, watcher_batch_id, coverage_lost):
        self._require_selected_catalog()
        if watcher_batch_id is not None and batch:
            return self._publish_selected_watcher(
                batch, watcher_batch_id, coverage_lost
            )
        if coverage_lost:
            self._check_selected_manifest()
        atoms, _ = partition_source_events(self._admitted, batch)
        try:
            return self.publish_pending_atoms(atoms, full=coverage_lost)
        except WorkbenchUnavailableError as error:
            if isinstance(error.__cause__, StaleProjectionBasis):
                raise error.__cause__ from None
            raise

    def _require_selected_catalog(self):
        if (
            self._selected_launch is not None
            and self._selected_launch.drift.is_set()
        ):
            raise WorkbenchUnavailableError("Selected catalog is fenced")

    def _check_selected_manifest(self):
        launch = self._selected_launch
        if launch is None or not launch.drift.is_set():
            try:
                live = resolve_changed_project(self._admitted, self._model)
                if live.manifest_sha256 == self._admitted.manifest_sha256:
                    return
            except OSError, ValueError, RuntimeError:
                pass
            if launch is not None:
                launch.catalog_drift()
        raise WorkbenchUnavailableError(
            "Selected watcher requires a catalog transition"
        )

    def selected_replacement(self):
        old = self._admitted
        live = resolve_changed_project(old, self._model)
        if (
            live.manifest_sha256 == old.manifest_sha256
            or live.manifest_path != old.manifest_path
            or live.control_relative != old.control_relative
        ):
            raise WorkbenchUnavailableError(
                "Selected successor Manifest is unavailable"
            )
        return pin_selected_schema_mode(
            with_storage_defaults(
                live,
                self.selection.default_workbench_storage,
                self.selection.default_journal_storage,
            )
        )

    def selected_continuation(self, selection, root_identity):
        if self._publication is None:
            raise WorkbenchUnavailableError(
                "Generation owner continuation is not established"
            )
        if self._publication.outcome_unknown is True:
            raise WorkbenchUnavailableError(
                "Selected publication outcome is unresolved"
            )
        if self.available:
            raise WorkbenchUnavailableError(
                "Selected predecessor is still live"
            )
        if self._selected_watcher is not None:
            receipt, sql, graph, *_ = self._selected_watcher
            if sql == "unknown" or graph == "unknown":
                raise WorkbenchUnavailableError(
                    "Selected watcher publication is unresolved"
                )
            self._publication.acknowledge_watcher(receipt, "fenced")
            self._selected_watcher = None
        return self._publication.prepare_continuation(selection, root_identity)

    def close_selected_continuity(self):
        if self._publication is not None:
            self._publication.close_continuity()

    def _publish_selected_watcher(self, batch, batch_id, coverage_lost):
        identity = (batch_id, json.dumps(batch, sort_keys=True), coverage_lost)
        if self._selected_watcher is not None:
            raise WorkbenchUnavailableError(
                "Previous selected watcher delivery is unresolved"
            )
        if self._selected_watcher is None:
            status = self._publication.admit_watcher(
                batch_id, batch, self._watcher_next_sequence
            )
            if (
                status.delivery_state != "active"
                or status.sql_state != "uncommitted"
            ):
                raise WorkbenchUnavailableError(
                    "Selected watcher delivery is unavailable"
                )
            self._selected_watcher = [
                status.receipt,
                status.sql_state,
                False,
                None,
                False,
                identity,
            ]
        receipt, sql, graph_done, _, sql_marked, admitted_identity = (
            self._selected_watcher
        )
        if admitted_identity != identity:
            raise WorkbenchUnavailableError(
                "Previous selected watcher delivery is unresolved"
            )

        if manifest_updated(self._admitted, batch) or coverage_lost:
            self._check_selected_manifest()
        self._commit_selected_watcher_sql(batch, coverage_lost, receipt, sql)
        if not sql_marked:
            self._publication.mark_watcher_sql(receipt, "committed")
            self._selected_watcher[4] = True

        self._confirm_selected_watcher_graph(
            batch, coverage_lost, receipt, graph_done
        )

        self._publication.acknowledge_watcher(receipt, "completed")
        result = self._selected_watcher[3]
        self._selected_watcher = None
        self._watcher_next_sequence += 1
        return result

    def _confirm_selected_watcher_graph(
        self, batch, coverage_lost, receipt, graph_done
    ):
        if graph_done == "unknown":
            raise WorkbenchUnavailableError(
                "Selected watcher Graph commit is unconfirmed"
            )
        if not graph_done:
            _, graph = partition_source_events(self._admitted, batch)
            if self._publication.binding.realization_options is not None and (
                graph or coverage_lost
            ):
                try:
                    self._rebuild_selected(
                        "import_edges", watcher_receipt=receipt
                    )
                except WatcherCommitUnconfirmed:
                    self._selected_watcher[2] = "unknown"
                    raise
            self._selected_watcher[2] = True

    def _commit_selected_watcher_sql(self, batch, coverage_lost, receipt, sql):
        if sql != "committed":
            if sql == "unknown":
                raise WorkbenchUnavailableError(
                    "Selected watcher publication remains unconfirmed"
                )
            atoms, _ = partition_source_events(self._admitted, batch)
            self.complete_startup_archive()
            if not self._archive_complete:
                raise WorkbenchUnavailableError(
                    "Archive Atom publication is pending"
                )
            try:
                if coverage_lost:
                    self.publish_pending_atoms(full=True)
                    result = None
                elif atoms:
                    result = self._publish_watched_atoms(
                        batch, watcher_receipt=receipt
                    )
                else:
                    result = None
                if result is None:
                    result = self._rebuild_selected(
                        "change_log", watcher_receipt=receipt
                    )
            except WatcherCommitUnconfirmed:
                self._selected_watcher[1] = "unknown"
                self._publication.mark_watcher_sql(receipt, "unknown")
                raise
            except StaleProjectionBasis as error:
                raise WorkbenchUnavailableError(
                    "Atom source basis advanced"
                ) from error
            self._selected_watcher[1] = "committed"
            self._selected_watcher[3] = result

    def publish_pending_atoms(self, events=(), *, full=False):
        with self._interface_lock:
            if self.typed_publication and self._atom_publication_failed:
                raise WorkbenchUnavailableError(
                    "Atom publication failed; explicit recovery required"
                )
            self._atom_reconcile_pending |= full
            self._pending_atom_events.update(
                {
                    (
                        event["operation"],
                        event["old_path"],
                        event["new_path"],
                    ): event
                    for event in events
                }
            )
            self.complete_startup_archive()
            if not self._archive_complete:
                raise WorkbenchUnavailableError(
                    "Archive Atom publication is pending"
                )
            if (
                not self._pending_atom_events
                and not self._atom_reconcile_pending
            ):
                return None
            pending = list(self._pending_atom_events.values())
            try:
                result = self._publish_watched_atoms(
                    pending, full=self._atom_reconcile_pending
                )
            except StaleProjectionBasis as error:
                if self.typed_publication:
                    self._atom_publication_failed = True
                raise WorkbenchUnavailableError(
                    "Atom source basis advanced"
                ) from error
            except WorkbenchUnavailableError:
                if self.typed_publication:
                    self._atom_publication_failed = True
                raise
            except (OSError, ValueError, RuntimeError) as error:
                if self.typed_publication:
                    self._atom_publication_failed = True
                raise WorkbenchUnavailableError(str(error)) from error
            self._pending_atom_events.clear()
            self._atom_reconcile_pending = False
            return result

    def _reconcile_atom_events(self, batch, *, watcher_receipt=None):
        self._pending_atom_events.update(
            {
                (row["operation"], row["old_path"], row["new_path"]): row
                for row in batch
            }
        )
        pending = list(self._pending_atom_events.values())
        history = (
            {"watcher_receipt": watcher_receipt}
            if watcher_receipt is not None
            else {}
        )
        try:
            if manifest_updated(
                self._current_selection or self._admitted, pending
            ):
                self._refresh_manifest()
            self._publish_watched_atoms(pending, full=True, **history)
        except (
            NativeManifestChanged,
            StaleProjectionBasis,
            WorkbenchUnavailableError,
        ):
            raise
        except (ValueError, RuntimeError) as error:
            raise WorkbenchUnavailableError(
                "Atom reconciliation pending"
            ) from error
        self._pending_atom_events.clear()

    def _publish_watched_graph(
        self, batch, *, full=False, confirm_commit=False
    ):
        basis = self.write_request(
            "graph_basis", {"events": batch, "full": full}
        )
        command = basis["graph"]
        if command is None:
            return
        try:
            submission = GraphPublication(
                instance_id=self.selection.instance_id,
                model_pin=self._model_pin,
                epoch=basis["epoch"],
                events=batch,
                full=full,
            )
            self._publish_capture(
                GRAPH_PUBLICATION_PATH,
                submission,
                graph=command,
                **({"confirm_watcher_graph": True} if confirm_commit else {}),
            )
        except StaleProjectionBasis as error:
            raise WorkbenchUnavailableError(
                "Graph source basis advanced"
            ) from error
        except (OSError, ValueError, RuntimeError) as error:
            raise WorkbenchUnavailableError(
                f"Graph source update pending: {error}"
            ) from error

    def _apply_atom_events(self, batch, *, retry=False, watcher_receipt=None):
        self._pending_atom_events.update(
            {
                (
                    event["operation"],
                    event["old_path"],
                    event["new_path"],
                ): event
                for event in batch
            }
        )
        pending = list(self._pending_atom_events.values())
        history = (
            {"watcher_receipt": watcher_receipt}
            if watcher_receipt is not None
            else {}
        )
        try:
            if manifest_updated(
                self._current_selection or self._admitted, pending
            ):
                self._refresh_manifest()
            self._publish_watched_atoms(pending, **history)
        except (
            NativeManifestChanged,
            StaleProjectionBasis,
            WorkbenchUnavailableError,
        ):
            raise
        except (ValueError, RuntimeError) as error:
            if retry:
                raise WorkbenchUnavailableError(
                    "Atom source update pending"
                ) from error
            _LOG.warning("Atom source update pending: %s", error)
        else:
            self._pending_atom_events.clear()

    def complete_startup_archive(self):
        with self._interface_lock:
            if self._archive_complete:
                return
            if self._archive_failed:
                raise WorkbenchUnavailableError(
                    "Archive publication failed; explicit recovery required"
                )
            try:
                self._publish_watched_atoms([], archive=True)
            except (ValueError, RuntimeError, OSError) as error:
                _LOG.warning("Archive source publication pending: %s", error)
                self._archive_failed = True
                raise WorkbenchUnavailableError(
                    "Archive source publication failed"
                ) from error
            else:
                self._archive_complete = True

    def _publish_watched_atoms(
        self,
        batch,
        *,
        full=False,
        archive=False,
        watcher_receipt=None,
    ):
        if self.typed_publication:
            self._require_selected_catalog()
            events = [] if full or archive else batch
            return self._publication.publish_atoms(
                self._source,
                {
                    "events": events,
                    "directories": sorted(
                        changed_project_directories(self._admitted, events)
                    ),
                    "full": full,
                    "archive": archive,
                },
                watcher_receipt=watcher_receipt,
            )
        if self._watcher_atom_attempt is not None:
            raise WorkbenchUnavailableError(
                "Current watcher Atom commit remains unconfirmed"
            )
        selection = self._current_selection
        if (
            watcher_receipt is not None
            and (selection or self._admitted).manifest_sha256
            != watcher_receipt.manifest_sha256
        ):
            watcher_receipt = self._rebind_current_watcher(watcher_receipt)
            selection = self._current_selection
        scope = AtomBasisRequest(
            events=batch,
            full=full,
            archive=archive,
            directories=changed_project_directories(
                selection or self._admitted, batch
            ),
            selection=selection,
        )
        base = self.write_request(
            "atom_basis",
            scope.model_dump(mode="json", exclude={"watcher_commit"}),
        )
        command = base["capture"]
        if command is None:
            if watcher_receipt is not None:
                self._publish_current_watcher_history(watcher_receipt)
            return
        submission = AtomPublication(
            instance_id=self.selection.instance_id,
            model_pin=self._model_pin,
            epoch=base["epoch"],
            operation=command["operation"],
            paths=command.get("paths", []),
            archive=archive,
            selection=selection,
            watcher_receipt=watcher_receipt,
        )
        if watcher_receipt is not None:
            result = self._publish_current_watcher_atom(submission, command)
        else:
            result = self._publish_capture(
                ATOM_PUBLICATION_PATH, submission, capture=command
            )
        if result.get("accepted") is not True:
            raise WorkbenchUnavailableError("Atom facts were not published")
        return result

    def _publish_current_watcher_atom(self, submission, command):
        with self._staged_capture(submission, capture=command) as stage:
            attempt = CurrentWatcherAtomAttempt(
                watcher_receipt=submission.watcher_receipt,
                generation=stage.generation,
                submitted_epoch=submission.epoch,
                model_pin=submission.model_pin,
                operation=submission.operation,
                paths=submission.paths,
            )
            self._watcher_atom_attempt = attempt
            self._watcher_atom_pending = self._pending_atom_events.copy()
            try:
                result = self._send_capture(ATOM_PUBLICATION_PATH, stage)
            except NativeManifestChanged, StaleProjectionBasis:
                if stage.refused or not stage.dispatched:
                    self._watcher_atom_attempt = None
                    self._watcher_atom_pending = None
                    raise
                result = None
            except OSError, RuntimeError, ValueError:
                result = None
            if (
                isinstance(result, dict)
                and set(result) == {"accepted", "epoch"}
                and result["accepted"] is True
                and type(result["epoch"]) is int
                and result["epoch"] == attempt.submitted_epoch + 1
            ):
                self._watcher_atom_attempt = None
                self._watcher_atom_pending = None
                stage.confirmed = True
                return result
            result = self._recover_current_watcher_atom()
            stage.confirmed = True
            return result

    def _recover_current_watcher_atom(self):
        attempt = self._watcher_atom_attempt
        try:
            live = resolve_changed_project(self._admitted, self._model)
            if (
                live.instance_id != attempt.watcher_receipt.instance_id
                or live.manifest_sha256
                != attempt.watcher_receipt.manifest_sha256
                or self._model_pin != attempt.model_pin
            ):
                raise ValueError("Watcher Atom publication binding changed")
            scope = AtomBasisRequest(
                events=[],
                directories=set(),
                selection=None,
                watcher_commit=attempt,
            )
            reply = self.write_request(
                "atom_basis", scope.model_dump(mode="json")
            )
            if not isinstance(reply, dict) or set(reply) != {"watcher_commit"}:
                raise ValueError("Watcher Atom proof unavailable")
            proof = CurrentWatcherAtomProof.model_validate_json(
                json.dumps(reply["watcher_commit"])
            )
            if (
                proof.model_dump(exclude={"accepted_epoch"})
                != attempt.model_dump()
                or proof.accepted_epoch != attempt.submitted_epoch + 1
            ):
                raise ValueError(
                    "Watcher Atom proof differs from its exact attempt"
                )
        except (OSError, RuntimeError, ValueError) as error:
            raise WorkbenchUnavailableError(
                "Current watcher Atom commit remains unconfirmed"
            ) from error
        for key, event in self._watcher_atom_pending.items():
            if self._pending_atom_events.get(key) is event:
                del self._pending_atom_events[key]
        self._watcher_atom_attempt = None
        self._watcher_atom_pending = None
        return {"accepted": True, "epoch": proof.accepted_epoch}

    def _send_capture(self, path, stage):
        return self._call(
            "POST",
            path,
            json={"generation": stage.generation},
            headers=self._lifecycle_headers(),
            _capture_stage=stage,
        )

    def _publish_capture(
        self, path, submission, *, confirm_watcher_graph=False, **sources
    ):
        with self._staged_capture(submission, **sources) as stage:
            try:
                result = self._send_capture(path, stage)
            except (OSError, RuntimeError, ValueError) as error:
                if stage.dispatched and not stage.refused:
                    if confirm_watcher_graph:
                        self._rust_batch[2] = "unknown"
                    raise WorkbenchUnavailableError(
                        "Publication outcome is unknown"
                    ) from error
                raise
            stage.confirmed = _capture_reply_confirmed(
                path, submission, result
            )
            if not stage.confirmed:
                if confirm_watcher_graph:
                    self._rust_batch[2] = "unknown"
                raise WorkbenchUnavailableError(
                    "Publication outcome is unknown"
                )
            return result

    @contextmanager
    def _staged_capture(
        self,
        submission,
        *,
        capture=None,
        graph=None,
        graph_after_atoms=False,
        source=None,
    ):
        source = self._source if source is None else source
        generation = str(uuid4())
        stage = _CaptureStage(generation)
        try:
            count = 0
            if graph is not None and not graph_after_atoms:
                count = source.stage_graph(
                    graph, self.sql_writer, generation, start=count
                )
            if capture is not None:
                count = source.stage_atoms(
                    capture, self.sql_writer, generation, start=count
                )
            if graph is not None and graph_after_atoms:
                count = source.stage_graph(
                    graph, self.sql_writer, generation, start=count
                )
            seal_capture(
                self.sql_writer,
                generation,
                submission.model_dump_json(),
                count,
            )
            yield stage
        finally:
            if stage.may_discard():
                try:
                    discard_capture(self.sql_writer, generation)
                except RuntimeError:
                    _LOG.warning(
                        "Could not discard source upload %s", generation
                    )

    def _refresh_manifest(self):
        try:
            self._current_selection = resolve_changed_project(
                self._admitted, self._model
            )
            self._current_selection = with_storage_defaults(
                self._current_selection,
                self.selection.default_workbench_storage,
                self.selection.default_journal_storage,
            )
        except RuntimeError as error:
            raise WorkbenchUnavailableError(
                "Project Manifest validation unavailable"
            ) from error

    def _projection_arguments(self):
        fields = {}
        if self._current_selection is not None:
            fields["selection"] = PROJECT_SELECTION.dump_python(
                self._current_selection, mode="json"
            )
        return fields

    def rebuild(self, target):
        with self._interface_lock:
            if self.typed_publication:
                return self._rebuild_selected(target)
            try:
                return self._publish_rebuild(target)
            except NativeManifestChanged as error:
                raise WorkbenchUnavailableError(
                    "Project Manifest changed during rebuild"
                ) from error

    def _rebuild_selected(self, target, *, watcher_receipt=None):
        self._require_selected_catalog()
        return self._orchestrator.rebuild_projection(
            target,
            instance_id=self.selection.instance_id,
            model_pin=self._model_pin,
            selection=self._admitted,
            read_basis=self._publication.rebuild_basis,
            publish=partial(
                self._publication.publish_rebuild,
                self._source,
                watcher_receipt=watcher_receipt,
            ),
            typed=True,
        )

    def _publish_rebuild(self, target):
        def read_basis(value):
            return self.write_request(
                "rebuild_basis", value, **self._projection_arguments()
            )

        def publish(submission, *, capture, graph):
            return self._publish_capture(
                REBUILD_PUBLICATION_PATH,
                submission,
                capture=capture,
                graph=graph,
            )

        return self._orchestrator.rebuild_projection(
            target,
            instance_id=self.selection.instance_id,
            model_pin=self._model_pin,
            selection=self._current_selection,
            read_basis=read_basis,
            publish=publish,
        )

    def write_request(self, operation, *args, **kwargs):
        if self.typed_publication:
            raise WorkbenchUnavailableError(
                "C115 Workbench operations are unavailable"
            )
        return self._call(
            "POST",
            DATABASE_PATH,
            json={
                "operation": operation,
                "args": args,
                "kwargs": kwargs,
                "instance_id": self.selection.instance_id,
            },
            headers=self._lifecycle_headers(),
        )

    def status(self, *, include_health: bool = False):
        if not include_health:
            return self._request("status")
        result = self._request("status", include_health=True)
        return result | {"worker_runs": self.worker_runs()}

    def worker_runs(self):
        return self._orchestrator.worker_runs()

    def _call(self, method, path, *, _capture_stage=None, **kwargs):
        try:
            if _capture_stage is not None:
                _capture_stage.dispatched = True
            response = self._http.request(method, path, **kwargs)
            envelope = response.json()
        except (httpx2.HTTPError, ValueError, RuntimeError) as error:
            raise WorkbenchUnavailableError(
                "Kernel unavailable; restart required"
            ) from error
        if isinstance(envelope, dict):
            if (
                response.is_success
                and set(envelope) == {"result"}
                and isinstance(envelope["result"], dict)
            ):
                return envelope["result"]
            fault = envelope.get("error")
            if isinstance(fault, dict) and isinstance(
                fault.get("message"), str
            ):
                errors = {
                    "manifest_changed": NativeManifestChanged,
                    "stale_projection_basis": StaleProjectionBasis,
                    "value_error": ValueError,
                    "query_error": QueryExecutionError,
                    "workbench_unavailable": WorkbenchUnavailableError,
                }
                code = fault.get("code")
                if (
                    _capture_stage is not None
                    and path
                    in {
                        ATOM_PUBLICATION_PATH,
                        GRAPH_PUBLICATION_PATH,
                        REBUILD_PUBLICATION_PATH,
                        FORMAL_PUBLICATION_PATH,
                    }
                    and response.status_code == 409
                    and set(envelope) == {"error"}
                    and set(fault) == {"code", "message"}
                    and code == "stale_projection_basis"
                ):
                    _capture_stage.refused = True
                if code in errors:
                    raise errors[code](fault["message"])
                if code in {"atom_not_found", "tool_input_invalid"}:
                    raise ExplicitBlockingRuntimeFailure(
                        code, fault["message"]
                    )
        raise RuntimeError("Kernel operation failed; see process diagnostics")

    def wait(self):
        return self._process.wait()

    def close(self):
        try:
            self._orchestrator.stop()
            if self._formal_host is not None:
                self._formal_host.close()
        finally:
            try:
                self._http.close()
            finally:
                status = _close_kernel_process(self._process, self._bootstrap)
        return status


def _close_kernel_process(process, bootstrap):
    if bootstrap is not None:
        bootstrap.close()
    elif process.poll() is None:
        with suppress(ProcessLookupError):
            process.terminate()
    status = process.wait()
    with suppress(Exception):
        os.write(
            2,
            (
                "C45_KERNEL_WAIT "
                + json.dumps(
                    {
                        "owner_pid": os.getpid(),
                        "kernel_pid": process.pid,
                        "status": status,
                    }
                )
                + "\n"
            ).encode(),
        )
    return status


def _start(
    selection,
    socket,
    write_grant,
    model_pin,
    snapshot,
    *,
    manifest_sha256,
    generation_database=None,
):
    engine = Path(__file__).resolve().parents[6]
    root = engine.parent
    paths = (engine,)
    environment = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(map(str, paths)),
        "ANECHOIC_KERNEL_WRITE_GRANT": write_grant,
    }
    command = [
        sys.executable,
        "-B",
        "-P",
        "-m",
        KERNEL_PROCESS_MODULE,
        "--socket",
        str(socket),
        "--model-generation",
        model_pin[0],
        "--model-sha256",
        model_pin[1],
        "--model-descriptor-sha256",
        model_pin[2],
        "--structure-snapshot",
        str(snapshot),
    ]
    for name in (
        "project_root",
        "control_root",
        "instance_id",
        "manifest_sha256",
        "host_project_root",
        "default_workbench_storage",
        "default_journal_storage",
    ):
        value = (
            manifest_sha256
            if name == "manifest_sha256"
            else getattr(selection, name)
        )
        if value is not None:
            command.extend(["--" + name.replace("_", "-"), value])
    if generation_database is not None:
        command.extend(["--generation-database", str(generation_database)])
    parent, child = socketpair()
    try:
        process = subprocess.Popen(
            command, cwd=root, env=environment, stdin=child, stdout=2
        )
    except BaseException:
        parent.close()
        raise
    finally:
        child.close()
    return process, parent


def _lifecycle_records(lines):
    try:
        for line in lines:
            record = json.loads(line)
            if record is None:
                return
            yield record
    except httpx2.HTTPError as error:
        raise WorkbenchUnavailableError(
            "Lifecycle capture interrupted"
        ) from error
    raise ValueError("Incomplete lifecycle capture")


def _bind_model(admitted, model):
    runtime = admitted.parameters.get("runtime", {})
    workbench = (
        runtime.get("iwe_console", runtime.get("workbench", {}))
        if isinstance(runtime, dict)
        else None
    )
    if not isinstance(workbench, dict):
        raise ValueError(
            "Project Manifest runtime.iwe_console must be a mapping"
        )
    return KernelBinding(
        selection=admitted,
        model_pin=model.generation_pin,
        relation_types=model.relation_types,
        inverses=model.inverses,
        requires_atom_state=model.requires_atom_state,
        requires_atom_header=model.requires_atom_header,
        requires_manifest_summary=model.declares_summary("Project Manifest"),
        ticket_labels=model.ticket_labels,
        status_domains=model.status_domains,
        realization_options=realization_options(admitted.root, workbench),
    )


def _retained_catalog(selection):
    engine = Path(__file__).resolve().parents[6]
    result = subprocess.run(
        (
            sys.executable,
            "-B",
            "-P",
            "-m",
            KERNEL_PROCESS_MODULE,
            "--probe-formal-binding",
            str(selection.root),
            selection.instance_id,
        ),
        cwd=engine.parent,
        env={**os.environ, "PYTHONPATH": str(engine)},
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        check=True,
    )
    return json.loads(result.stdout)


def _retained_selection(retained, selected):
    if retained is None:
        return None
    prior = PROJECT_SELECTION.validate_json(json.dumps(retained["selection"]))
    if prior.parameters.get("runtime") != selected.parameters.get("runtime"):
        return None
    return prior


@contextmanager
def _kernel_binding(
    args, *, kernel="Current", current_stop=None, selected_stop=None
):
    orchestrator = (
        Orchestrator(stopped=selected_stop)
        if selected_stop is not None
        else Orchestrator(stopped=current_stop.stopped)
        if current_stop is not None
        else Orchestrator()
    )
    if current_stop is not None:
        current_stop.bind_orchestrator(orchestrator)
    selection = select_project(args, reviewed_native_model())
    selected = with_storage_defaults(
        selection,
        args.default_workbench_storage,
        args.default_journal_storage,
    )
    if kernel == "C115":
        selected = pin_selected_schema_mode(selected)
    runtime = selected.parameters.get("runtime", {})
    workbench = runtime.get("iwe_console", runtime.get("workbench", {}))
    retained = (
        _retained_catalog(selected)
        if kernel == "Current" and workbench.get("storage", "disk") == "disk"
        else None
    )
    prior = _retained_selection(retained, selected)
    with run_manifest_runtime(
        selection,
        orchestrator=orchestrator,
        watch=False,
        retained=retained if prior is not None else None,
    ) as (_, snapshot, model):
        current = select_project(args, model)
        if current != selection:
            raise ValueError("Project binding changed")
        active = replace(selected, structure_snapshot=snapshot)
        admitted = (
            replace(prior, structure_snapshot=snapshot)
            if prior is not None
            else active
        )
        binding = _bind_model(admitted, model)
        yield (
            binding,
            orchestrator,
            model,
            active if active != admitted else None,
        )


@contextmanager
def kernel_client(args, *, selected_launch=None, current_stop=None):
    kernel = selected_kernel()
    if selected_launch is not None and kernel != "C115":
        raise WorkbenchUnavailableError(
            "Selected restart cannot change kernel mode"
        )
    if current_stop is not None and kernel != "Current":
        raise WorkbenchUnavailableError("Current stop requires Current mode")
    options = {"generation_owner": True} if kernel == "C115" else {}
    if current_stop is not None:
        options["current_stop"] = current_stop
    binding_options = {"kernel": kernel} if kernel == "C115" else {}
    if selected_launch is not None:
        binding_options["selected_stop"] = selected_launch.stopped
    if current_stop is not None:
        binding_options["current_stop"] = current_stop
    with _kernel_binding(args, **binding_options) as (
        binding,
        orchestrator,
        model,
        current_selection,
    ):
        selection = binding.selection
        journal = journal_storage(selection.parameters) == "duckdb"
        rust_watcher = None
        try:
            rust_watcher = RustEvents(selection)
            with _open_kernel(
                args,
                binding,
                model,
                orchestrator,
                current_selection=current_selection,
                selected_launch=selected_launch,
                **options,
            ) as client:
                from ._query_generation_launch import selected_generation

                query_owner = (
                    selected_generation(client, binding)
                    if kernel == "C115"
                    else nullcontext()
                )
                with query_owner:
                    yield from _run_source_owner(
                        client,
                        selection,
                        journal,
                        rust_watcher,
                        current_stop,
                        selected_launch,
                    )
        finally:
            if rust_watcher is not None:
                rust_watcher.close()


def _run_source_owner(
    client, selection, journal, rust_watcher, current_stop, selected_launch
):
    """Keep the existing source owner alive for the duration of the Backend."""
    rust_thread = None
    source_stop = threading.Event()
    if current_stop is not None:
        current_stop.bind_source_stop(source_stop)
    if selected_launch is not None:
        selected_launch.bind_source_stop(source_stop)
    stopped, thread = relay_source_events(
        client, None, journal=journal, stopped=source_stop
    )
    try:
        rust_thread = relay_rust_events(
            client, rust_watcher, stopped, _send_events
        )
        client._formal_host = FormalHost(client, _bind_model)
        client._formal_host.start()
        yield client
    finally:
        stopped.set()
        if current_stop is not None and current_stop.stopped.is_set():
            client.wait()
        thread.join()
        if rust_thread is not None:
            rust_thread.join()


def _admit_generation_target(kernel, generation_owner, generation_target):
    if generation_owner and (
        kernel != "Current" or generation_target is not None
    ):
        raise ValueError("Generation owner requires a private Python Runtime")
    if generation_target is not None:
        if kernel != "Current":
            raise ValueError("Generation producer requires the Python owner")
        generation_target = Path(generation_target)
        parent = generation_target.parent
        info = parent.stat()
        if (
            not generation_target.is_absolute()
            or parent.resolve(strict=True) != parent
            or not parent.is_dir()
            or info.st_uid != os.getuid()
            or info.st_mode & 0o077
            or generation_target.exists()
            or generation_target.is_symlink()
        ):
            raise ValueError(
                "Generation target directory is unavailable or unsafe"
            )
    return generation_target


@contextmanager
def _open_kernel(
    args,
    binding,
    model,
    orchestrator,
    *,
    current_selection=None,
    kernel="Current",
    selected_launch=None,
    current_stop=None,
    generation_target=None,
    generation_owner=False,
):
    generation_target = _admit_generation_target(
        kernel, generation_owner, generation_target
    )
    snapshot = binding.selection.structure_snapshot
    with TemporaryDirectory(prefix="anechoic-db-", dir="/tmp") as directory:
        socket = Path(directory).resolve() / "db.sock"
        publication = (
            SelectedPublication(
                socket,
                binding,
                continuation=selected_launch.continuation
                if selected_launch is not None
                else None,
            )
            if kernel == "C115"
            else None
        )
        with (
            closing(
                SourceProviders(
                    args,
                    snapshot,
                    stop_evidence=(
                        selected_launch.stop_evidence
                        if selected_launch is not None
                        else None
                    ),
                )
            ) as source,
            httpx2.Client(
                transport=httpx2.HTTPTransport(uds=str(socket)),
                base_url="http://anechoic-kernel",
                trust_env=False,
                timeout=None,
            ) as http,
        ):
            if publication is None:
                write_grant = token_urlsafe(32)
                writer = KernelWrite(
                    socket,
                    args.instance_id,
                    write_grant=write_grant,
                )
                process = _start(
                    args,
                    socket,
                    write_grant,
                    binding.model_pin,
                    snapshot,
                    manifest_sha256=binding.selection.manifest_sha256,
                    **(
                        {
                            "generation_database": socket.parent
                            / "generation.duckdb"
                        }
                        if generation_target is not None or generation_owner
                        else {}
                    ),
                )
                if selected_launch is not None:
                    selected_launch.bind_process(process[0])
            else:
                writer = None
                process = publication.launch()
                if selected_launch is not None:
                    selected_launch.bind_process(process[0])
            client = None
            body_completed = False
            try:
                if current_stop is not None:
                    current_stop.bind_process(process[0])
                client = KernelClient(
                    args,
                    process,
                    http,
                    socket,
                    writer,
                    orchestrator,
                    snapshot,
                    source,
                    publication=publication,
                    selected_launch=selected_launch,
                    generation_build=generation_target is not None
                    or generation_owner,
                )
                try:
                    client.start(
                        binding, model, current_selection=current_selection
                    )
                except Exception as error:
                    if selected_launch is None:
                        raise
                    raise SelectedStartupUnexposed(
                        "Selected startup failed"
                    ) from error
                yield client
                body_completed = True
            finally:
                if client is None:
                    status = _close_kernel_process(*process)
                else:
                    status = client.close()
                if generation_target is not None and body_completed:
                    finish_generation(
                        socket.parent / "generation.duckdb",
                        generation_target,
                        status,
                    )
