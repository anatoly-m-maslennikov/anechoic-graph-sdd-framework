"""Native query source watching and projection refresh."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from copy import deepcopy
from dataclasses import replace
from pathlib import Path, PurePosixPath
from uuid import UUID

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    ADAPTERS_C30__pub import (
    CEILINGS,
    ReadContext,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    carriers.header.header__shared import (
    project_goal_filename,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    settings.project.manifest_pin__pub import (
    NativeManifestChanged,
    check_native_manifest,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    structure.structure__shared import (
    read_structure,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    NativeProjectSelection,
    realization_options,
    resolve_native_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_basis__pub import (
    projection_capture_request,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    require_capture_binding,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_merge__pub import (
    merge_delta,
    require_delta_scope,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_types import (
    AtomDiscoveryError,
    NativeCapture,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    StaleProjectionBasis,
)
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    is_trace_path,
)

from ..errors import WorkbenchUnavailableError
from .. import boundary_tables, realization_projection
from .. import native_realization_helpers as realization_helpers
from ..native_projection import (
    project_native,
    replace_component_metrics,
)
from ..package_audit import replace_package_audit
from ..query_store import QueryStore
from .atom_result_publication import publish_atom_capture
from .atom_staging import record_atom_failure, stage_atoms
from .formal_rebuild_store import record_formal_manifest_source


class NativeQueryProjection:
    def _import_options(self, workbench: dict):
        return realization_options(self._root, workbench)

    def _prepare_realization(
        self,
        store,
        *,
        changes=None,
        force_parse=False,
        structure_changed=False,
    ):
        assert self._realization_options is not None
        assert self._realization_client is not None
        return realization_projection.prepare(
            store,
            self._realization_client,
            self.selection,
            self._realization_options,
            changes=changes,
            force_parse=force_parse,
            structure_changed=structure_changed,
            defer_analysis=bool(
                self._inputs.model_generation
                and self.selection.structure_snapshot
            ),
        )

    def _publish_realization_metadata(
        self, store, capture, graph_metadata=None, *, selection=None
    ):
        return realization_helpers.publish_metadata(
            self,
            store,
            capture,
            graph_metadata,
            boundary_tables,
            replace_package_audit,
            replace_component_metrics,
            selection=selection,
        )

    def _refresh_traces(self, store: QueryStore, paths: set[str]) -> None:
        def publish():
            staged = {}
            realization_helpers.refresh_traces(
                self,
                store,
                paths,
                replace_package_audit,
                lambda: staged.update(self._stage_graph_results(store)),
            )
            self._finish_graph_results(store, staged)

        with store._lock:
            store._result_sessions.publish(publish)

    def _stage_graph_results(self, store, *, structure_changed=False):
        from .native_query_rebuild import REALIZATION_RESULT_INPUTS

        if structure_changed:
            return store.prepare_result_rebuild()
        return store.prepare_result_rebuild(
            tables=set(REALIZATION_RESULT_INPUTS)
        )

    def _finish_graph_results(self, store, staged):
        if staged:
            replaced = store.commit_result_rebuild(staged, preserve_ids=True)
            self._workspaces.replace_result_ids(replaced)

    @staticmethod
    def _changed_paths(batch):
        return {
            path
            for change in batch
            for key in ("old_path", "new_path")
            if (path := change.get(key)) is not None
        }

    def _structure_changed(self, paths):
        snapshot = self.selection.structure_snapshot
        return (
            snapshot is not None
            and snapshot.relative_to(self._root).as_posix() in paths
        )

    def _publish_watched_graph(self, store, prepared, structure_changed):
        def publish_generation():
            staged = {}

            def publish(graph, capture):
                bindings = realization_projection.publish(
                    store,
                    graph,
                    prepared,
                    selection=self.selection,
                    model_pin=self._inputs.model_generation,
                )
                self._publish_realization_metadata(store, capture, bindings)
                if structure_changed:
                    from .lifecycle_catalog import publish_lifecycle_catalog

                    publish_lifecycle_catalog(
                        store._connection,
                        self._inputs.model_generation,
                        self.selection,
                    )
                staged.update(
                    self._stage_graph_results(
                        store, structure_changed=structure_changed
                    )
                )

            if structure_changed:
                self._project(
                    store,
                    capture=self._capture,
                    before_commit=publish,
                    selection=self._projection_selection,
                )
            else:
                with self._transaction(store):
                    publish(store._projection.graph, self._capture)
            self._finish_graph_results(store, staged)

        with store._lock:
            store._result_sessions.publish(publish_generation)
        self._schedule_analysis()

    def graph_basis(self, scope):
        store = self._owner()
        batch = [event.model_dump() for event in scope.events]
        command = None
        if (batch or scope.full) and self._realization_options is not None:
            paths = self._changed_paths(batch)
            if not scope.full and self._only_trace_paths(paths):
                with store._lock:
                    nodes = realization_helpers.trace_nodes(
                        store._connection, self._root, paths
                    )
                command = {"operation": "traces", "nodes": nodes}
            else:
                command = realization_projection.graph_command(
                    self.selection,
                    self._realization_options,
                    lambda: realization_projection.source_basis(store),
                    lambda: realization_projection.hash_basis(store),
                    changes=None if scope.full else batch,
                    defer_analysis=bool(
                        self._inputs.model_generation
                        and self.selection.structure_snapshot
                    ),
                    structure_changed=(
                        scope.full or self._structure_changed(paths)
                    ),
                )
        return {"epoch": self._realization_epoch, "graph": command}

    def _received_graph(self, store, response):
        if response is None:
            return None
        if set(response) == {"result"}:
            return response["result"]
        if isinstance(response.get("capture"), dict):
            with store._lock, self._transaction(store):
                realization_projection.record_failure(
                    store._connection, response["capture"]
                )
        raise ValueError(
            response.get("error", "Invalid Realization capture response")
        )

    def publish_graph(self, submission, response, *, generation=None):
        if (
            submission.instance_id != self.selection.instance_id
            or tuple(submission.model_pin) != self._inputs.model_generation
        ):
            raise ValueError(
                "Graph publication Project or Model binding differs"
            )
        if submission.epoch != self._realization_epoch:
            raise StaleProjectionBasis("Graph publication basis has changed")
        if (
            not submission.events and not submission.full
        ) or self._realization_options is None:
            raise ValueError("Graph publication scope is unavailable")
        store = self._owner()
        result = self._received_graph(store, response)
        paths = self._changed_paths(
            event.model_dump() for event in submission.events
        )
        if not submission.full and self._only_trace_paths(paths):
            if not isinstance(result, dict):
                raise ValueError("Invalid trace publication result")
            connection = store._connection

            def publish_traces():
                staged = {}
                with self._transaction(store):
                    nodes = realization_helpers.trace_nodes(
                        connection, self._root, paths
                    )
                    realization_projection.publish_trace_evidence(
                        connection,
                        result,
                        self.selection,
                        self._inputs.model_generation,
                        generation,
                    )
                    realization_helpers.publish_traces(
                        self,
                        connection,
                        nodes,
                        result["trace"],
                        replace_package_audit,
                    )
                    staged.update(self._stage_graph_results(store))
                self._finish_graph_results(store, staged)

            with store._lock:
                store._result_sessions.publish(publish_traces)
        else:
            if not isinstance(result, dict):
                raise ValueError("Invalid graph publication result")
            prepared = realization_projection.prepared_graph(
                realization_projection.source_basis(store),
                result,
                generation=generation,
            )
            if prepared is None:
                return {"accepted": True, "epoch": self._realization_epoch}
            structure_changed = self._structure_changed(paths)
            if submission.full:
                from .lifecycle_catalog import structure_matches_catalog

                with store._lock:
                    structure_changed = not structure_matches_catalog(
                        store._connection, self.selection
                    )
            self._publish_watched_graph(store, prepared, structure_changed)
        self._realization_epoch += 1
        return {"accepted": True, "epoch": self._realization_epoch}

    def _watch_realization_changes(self, store: QueryStore, batch) -> None:
        try:
            paths = self._changed_paths(batch)
            if self._only_trace_paths(paths):
                self._refresh_traces(store, paths)
                return
            structure_changed = self._structure_changed(paths)
            prepared = self._prepare_realization(
                store, changes=batch, structure_changed=structure_changed
            )
            if prepared is not None:
                self._publish_watched_graph(store, prepared, structure_changed)
        except Exception as error:
            print(
                f"Realization Graph refresh failed. Batch discarded. {error}",
                file=sys.stderr,
            )

    def _watch_atom_changes(
        self, store: QueryStore, batch, pending, selection=None
    ):
        changed = self._atom_source_paths(batch)
        if changed is not None and not changed:
            return pending
        pending = (
            None if changed is None or pending is None else pending | changed
        )
        try:
            self._retain_capture(
                self._refresh_atom_sources(store, pending, selection)
            )
        except Exception as error:
            print(f"Native Atom refresh failed: {error}", file=sys.stderr)
            return pending
        return set()

    def _atom_source_paths(
        self, batch, directories=None
    ) -> set[PurePosixPath] | None:
        return realization_helpers.atom_source_paths(
            self, batch, project_goal_filename, directories
        )

    def atom_basis(self, scope):
        proof = getattr(scope, "watcher_commit", None)
        if proof is not None:
            return self._watcher_commit_basis(scope, proof)
        self._owner()
        selection = scope.selection or self._projection_selection
        self._admit_projection_selection(selection)
        same = selection == self._projection_selection
        if scope.archive:
            if not self._archive_pending:
                return {"epoch": self._capture_epoch, "capture": None}
            if scope.events or scope.full or scope.directories:
                raise ValueError("Invalid Archive capture scope")
            paths = (
                set(map(PurePosixPath, self._archive_pending))
                if same
                else None
            )
            return {
                "epoch": self._capture_epoch,
                "capture": projection_capture_request(
                    selection,
                    previous=self._capture if same else None,
                    paths=paths,
                    domains=self._inputs.status_domains,
                ),
            }
        paths = (
            self._atom_source_paths(
                (event.model_dump() for event in scope.events),
                scope.directories,
            )
            if same and not scope.full
            else None
        )
        request = None
        if paths is None or paths:
            request = projection_capture_request(
                selection,
                previous=self._capture if same else None,
                paths=paths,
                domains=self._inputs.status_domains,
            )
        return {"epoch": self._capture_epoch, "capture": request}

    def _watcher_commit_basis(self, scope, proof):
        if (
            scope.events
            or scope.directories
            or scope.full
            or scope.archive
            or scope.selection is not None
        ):
            raise ValueError("Mixed watcher commit proof request")
        with self._interface_lock:
            self._owner()
            requested = proof.model_dump(mode="json")
            entry = self._watcher_batches.lookup(requested["watcher_receipt"])
            recorded = entry.get("atom_commit")
            if (
                entry["sql_state"] != "committed"
                or self._watcher_batches.uncertain
                or recorded is None
                or self._projection_selection.manifest_sha256
                != requested["watcher_receipt"]["manifest_sha256"]
                or {
                    key: value
                    for key, value in recorded.items()
                    if key != "accepted_epoch"
                }
                != requested
                or tuple(requested["model_pin"])
                != self._inputs.model_generation
            ):
                raise ValueError("Watcher Atom commit proof is unavailable")
            return {"watcher_commit": deepcopy(recorded)}

    def publish_atoms(self, submission, prepared_capture, *, generation=None):
        with self._interface_lock:
            store = self._owner()
            if submission.epoch != self._capture_epoch:
                raise StaleProjectionBasis(
                    "Atom publication basis has changed"
                )
            selection = submission.selection or self._projection_selection
            self._admit_projection_selection(selection)
            receipt = getattr(submission, "watcher_receipt", None)
            if receipt is not None and hasattr(receipt, "model_dump"):
                receipt = receipt.model_dump(mode="json")
            self._validate_watcher_atom_receipt(
                receipt, selection, submission, generation
            )
            watcher = (
                self._watcher_entry(receipt, selection=selection)
                if receipt is not None
                else None
            )
            attempt = None
            if watcher is not None:
                if watcher.get("atom_commit") is not None:
                    raise ValueError(
                        "Watcher Atom publication already committed"
                    )
                attempt = {
                    "watcher_receipt": receipt.copy(),
                    "generation": str(generation),
                    "submitted_epoch": submission.epoch,
                    "model_pin": list(submission.model_pin),
                    "operation": submission.operation,
                    "paths": list(submission.paths),
                }
            capture = self._prepare_atom_publication(
                submission, prepared_capture, selection, store
            )
            self._retain_capture(
                self._publish_atom_capture(
                    store,
                    capture,
                    selection,
                    incremental=submission.operation == "capture_delta",
                    generation=generation,
                    coverage=submission.paths,
                    archive=submission.archive,
                    watcher=watcher,
                )
            )
            if watcher is not None:
                watcher["sql_state"] = "committed"
                if self._capture_epoch != submission.epoch + 1:
                    raise ValueError("Watcher Atom accepted epoch differs")
                watcher["atom_commit"] = attempt | {
                    "accepted_epoch": self._capture_epoch
                }
            return {"accepted": True, "epoch": self._capture_epoch}

    def _prepare_atom_publication(
        self, submission, prepared_capture, selection, store
    ):
        if submission.archive and (
            not self._archive_pending
            or (
                submission.operation == "capture_delta"
                and set(submission.paths) != set(self._archive_pending)
            )
        ):
            raise StaleProjectionBasis("Archive publication scope has changed")
        if isinstance(prepared_capture, AtomDiscoveryError):
            self._record_atom_failure(store, None, prepared_capture)
            raise prepared_capture
        domains = self._inputs.status_domains
        if submission.operation == "capture":
            require_capture_binding(prepared_capture, selection, domains)
            if prepared_capture.deferred_archives is not None:
                raise ValueError("Atom refresh requires a complete capture")
            capture = prepared_capture
        else:
            if selection != self._projection_selection:
                raise StaleProjectionBasis(
                    "Capture delta requires the same Project Manifest"
                )
            manifest = selection.manifest_path.relative_to(
                selection.root
            ).as_posix()
            require_delta_scope(prepared_capture, submission.paths, manifest)
            capture = merge_delta(
                self._capture,
                prepared_capture,
                selection.root,
                selection.manifest_path,
                domains,
            )
        return capture

    def _validate_watcher_atom_receipt(
        self, receipt, selection, submission, generation
    ):
        if receipt is not None:
            if selection.manifest_sha256 != receipt["manifest_sha256"]:
                raise ValueError("Foreign or stale watcher receipt")
            if (
                submission.archive
                or submission.instance_id != self.selection.instance_id
                or submission.model_pin != self._inputs.model_generation
                or generation is None
                or str(UUID(str(generation))) != str(generation)
                or UUID(str(generation)).int == 0
            ):
                raise ValueError("Invalid watcher Atom publication binding")

    def _manifest_needs_reload(self, previous: NativeCapture | None) -> bool:
        reader = ReadContext(
            roots=[str(self.selection.root)], limits=dict(CEILINGS)
        )
        try:
            check_native_manifest(reader, self.selection, previous)
        except NativeManifestChanged, OSError:
            return True
        return False

    def publish_formal_binding(
        self, job, selection, inputs, capture, stage, **guards
    ):
        from .formal_binding_publication import publish_formal_binding

        return publish_formal_binding(
            self, job, selection, inputs, capture, stage, **guards
        )

    def _admit_projection_selection(self, selection):
        current = self.selection
        if (
            selection.root != current.root
            or selection.control_root != current.control_root
            or selection.control_relative != current.control_relative
            or selection.host_root != current.host_root
            or selection.instance_id != current.instance_id
            or selection.structure_snapshot != current.structure_snapshot
            or selection.project_name != current.project_name
            or selection.project_prefix != current.project_prefix
            or selection.manifest_ref.partition("@")[0]
            != current.manifest_ref.partition("@")[0]
        ):
            raise ValueError("Project identity changed. Restart required.")

    def _capture_for_projection(
        self, paths=None, selection=None
    ) -> tuple[NativeCapture, NativeProjectSelection]:
        from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_process_client__pub import (
            capture_project,
        )

        if selection is not None and selection != self._projection_selection:
            return capture_project(
                selection,
                domains=self._inputs.status_domains,
            ), selection
        selection = self._projection_selection
        try:
            return capture_project(
                selection,
                previous=self._capture,
                paths=paths,
                domains=self._inputs.status_domains,
            ), selection
        except NativeManifestChanged:
            if self._inputs.validate_manifest is None:
                raise
            selection = resolve_native_project(
                self._root,
                self.selection.control_relative,
                validate_manifest=self._inputs.validate_manifest,
                require_atom_state=self._inputs.require_atom_state,
                require_atom_header=self._inputs.require_atom_header,
                require_manifest_summary=self._inputs.require_manifest_summary,
            )
            if (
                selection.project_name != self.selection.project_name
                or selection.project_prefix != self.selection.project_prefix
                or selection.manifest_ref.partition("@")[0]
                != self.selection.manifest_ref.partition("@")[0]
            ):
                raise ValueError(
                    "Project identity changed. Restart required."
                ) from None
            selection = replace(
                selection,
                structure_snapshot=self.selection.structure_snapshot,
            )
            return capture_project(
                selection,
                domains=self._inputs.status_domains,
            ), selection

    def _refresh_atom_sources(
        self,
        store: QueryStore,
        paths: set[PurePosixPath] | None,
        selection=None,
    ) -> NativeCapture:
        try:
            capture, selection = self._capture_for_projection(paths, selection)
        except AtomDiscoveryError as error:
            self._record_atom_failure(store, None, error)
            raise
        return self._publish_atom_capture(
            store,
            capture,
            selection,
            coverage=paths or (),
            incremental=paths is not None
            and selection == self._projection_selection,
        )

    def _retain_capture(self, capture):
        self._capture = capture
        self._capture_epoch += 1
        self._schedule_analysis()

    def _schedule_analysis(self):
        if (
            not hasattr(self, "_analysis_lock")
            or not self._startup_complete
            or self._store is None
            or self._watch_stop.is_set()
        ):
            return
        with self._analysis_lock:
            self._analysis_dirty = True
            if (
                self._analysis_thread is None
                and getattr(self, "_analysis_batch", None) is None
            ):
                self._analysis_thread = threading.Thread(
                    target=self._run_deferred_analysis, daemon=True
                )
                self._analysis_thread.start()

    def begin_analysis_batch(self, token):
        """Fence an owned Atom and Graph batch before its first publication."""
        if not self._valid_analysis_batch_token(token):
            raise ValueError("Invalid analysis batch identity")
        with self._analysis_lock:
            if self._watch_stop.is_set() or self._analysis_batch is not None:
                raise WorkbenchUnavailableError(
                    "Analysis batch is unavailable"
                )
            self._analysis_batch = token
            worker = self._analysis_thread
        if worker is not None:
            worker.join()
        with self._analysis_lock:
            if self._watch_stop.is_set() or self._analysis_thread is not None:
                raise WorkbenchUnavailableError(
                    "Analysis batch settlement is unavailable"
                )
        return {"batch": token}

    def complete_analysis_batch(self, token):
        """Release only the settled batch and schedule its current basis."""
        if not self._valid_analysis_batch_token(token):
            raise ValueError("Invalid analysis batch identity")
        with self._analysis_lock:
            if (
                self._watch_stop.is_set()
                or self._analysis_batch is None
                or self._analysis_batch != token
            ):
                raise WorkbenchUnavailableError(
                    "Analysis batch identity changed"
                )
            self._analysis_batch = None
            if self._analysis_dirty and self._analysis_thread is None:
                self._analysis_thread = threading.Thread(
                    target=self._run_deferred_analysis, daemon=True
                )
                self._analysis_thread.start()
        return {"batch": token}

    @staticmethod
    def _valid_analysis_batch_token(token):
        return (
            isinstance(token, str)
            and len(token) == 32
            and all(character in "0123456789abcdef" for character in token)
        )

    def _execute_deferred_analysis(self, inputs):
        engine = Path(__file__).resolve().parents[3]
        env = {**os.environ, "PYTHONPATH": str(engine)}
        module = (
            "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
            "FEATURE_IMPORT_GRAPH_C61.analysis.deferred_analysis"
        )
        with self._analysis_lock:
            if self._watch_stop.is_set():
                raise RuntimeError("Analysis stopping")
            process = subprocess.Popen(
                [sys.executable, "-B", "-P", "-m", module],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=engine,
                env=env,
                start_new_session=True,
            )
            self._analysis_process = process
        try:
            stdout, stderr = process.communicate(json.dumps(inputs))
        finally:
            with self._analysis_lock:
                self._analysis_process = None
        if process.returncode:
            raise RuntimeError(stderr[-2048:])
        return json.loads(stdout)

    @staticmethod
    def _read_deferred_analysis(store):
        """Read analysis inputs and their committed basis together."""
        with store._lock:
            if not store._connection.execute(
                "SELECT 1 FROM information_schema.tables WHERE table_schema = 'ops' "
                "AND table_name = 'realization_analysis_inputs'"
            ).fetchone():
                return None
            row = store._connection.execute(
                "SELECT payload FROM ops.realization_analysis_inputs"
            ).fetchone()
            if row is None:
                return None
            inputs = json.loads(row[0])
            if "specs" not in inputs:
                return None
            return inputs, realization_projection.analysis_basis(
                store._connection
            )

    def _run_deferred_analysis(self):
        rejected_basis = None
        while True:
            with self._analysis_lock:
                if (
                    not self._analysis_dirty
                    or self._watch_stop.is_set()
                    or getattr(self, "_analysis_batch", None) is not None
                ):
                    self._analysis_thread = None
                    return
                self._analysis_dirty = False
            store = self._store
            try:
                snapshot = self._read_deferred_analysis(store)
                if snapshot is None or snapshot[1] == rejected_basis:
                    continue
                inputs, basis = snapshot
                result = self._execute_deferred_analysis(inputs)
                with store._lock:

                    def publish(store=store, basis=basis, result=result):
                        realization_projection.publish_analysis(
                            store._connection,
                            basis,
                            result["measurements"],
                            result["state"],
                        )
                        self._finish_graph_results(
                            store, self._stage_graph_results(store)
                        )

                    store._result_sessions.publish(publish)
            except Exception as error:  # noqa: BLE001
                continue_pending = False
                try:
                    if not self._watch_stop.is_set():
                        print(
                            f"Deferred Realization analysis failed: {error}; "
                            f"kernel_pid={os.getpid()} owner_pid={os.getppid()}",
                            file=sys.stderr,
                        )
                    if isinstance(
                        error, realization_projection.StaleAnalysisBasis
                    ):
                        rejected_basis = basis
                        continue_pending = True
                finally:
                    if not continue_pending:
                        with self._analysis_lock:
                            self._analysis_thread = None
                if not continue_pending:
                    return

    def _stage_atom_capture(self, store, capture, selection, **scope):
        model_pin = self._inputs.model_generation
        stage_atoms(
            store._connection,
            capture,
            selection,
            model_sha256=model_pin[1] if model_pin is not None else None,
            **scope,
        )
        if selection.manifest_sha256 != self.selection.manifest_sha256:
            record_formal_manifest_source(store._connection, selection)

    def _publish_atom_capture(
        self,
        store,
        capture,
        selection,
        *,
        incremental=False,
        coverage=(),
        generation=None,
        archive=False,
        watcher=None,
    ):
        options = {
            "incremental": incremental,
            "coverage": coverage,
            "generation": generation,
            "archive": archive,
            "watcher": watcher,
        }
        with store._lock:
            return store._result_sessions.publish(
                lambda: publish_atom_capture(
                    self, store, capture, selection, options
                )
            )

    @staticmethod
    def _record_atom_failure(store, capture, error):
        if (
            store._result_sessions is not None
            and store._result_sessions.needs_rebase(error)
        ):
            return
        with store._lock:
            try:
                record_atom_failure(store._connection, capture, error)
            except Exception as diagnostic_error:
                print(
                    f"Could not record Atom publication failure: {diagnostic_error}",
                    file=sys.stderr,
                )

    def _component_ids(self) -> list[str]:
        component_ids = ["C00"]
        if (
            self._realization_options is not None
            and self.selection.structure_snapshot is not None
        ):
            component_ids.extend(
                read_structure(self.selection.structure_snapshot).components
            )
        return component_ids

    def _project(
        self,
        store: QueryStore,
        *,
        use_retained=False,
        before_commit=None,
        capture: NativeCapture | None = None,
        read_only=False,
        publish_lifecycle=False,
        record_failure=True,
        selection=None,
        stage_scope=None,
        after_stage=None,
    ) -> NativeCapture:
        after_stage = after_stage or (lambda: None)
        if capture is None:
            from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_process_client__pub import (
                capture_project,
            )

            if read_only:
                capture, selection = self._capture_for_projection(
                    selection=selection
                )
            else:
                capture = capture_project(
                    selection or self.selection,
                    domains=self._inputs.status_domains,
                )
        selection = selection or self.selection
        stage = stage_scope is not None or capture is not self._capture

        def finish(graph) -> None:
            if publish_lifecycle:
                from .lifecycle_catalog import publish_lifecycle_catalog

                publish_lifecycle_catalog(
                    store._connection, self._inputs.model_generation, selection
                )
            if before_commit is None:
                self._publish_realization_metadata(store, capture)
            else:
                before_commit(graph, capture)
            if stage:
                self._stage_atom_capture(
                    store,
                    capture,
                    selection,
                    **(stage_scope or {}),
                )
            after_stage()

        try:
            project_native(
                store,
                capture,
                relation_types=self._inputs.relation_types,
                component_ids=self._component_ids(),
                inverses=self._inputs.inverses,
                selection=selection,
                use_retained=use_retained,
                before_commit=finish,
            )
        except Exception as error:
            if stage and record_failure:
                self._record_atom_failure(store, capture, error)
            raise
        self._projection_selection = selection
        scope = stage_scope or {}
        if stage and (scope.get("archive") or scope.get("previous") is None):
            self._archive_pending = capture.deferred_archives or ()
        return capture

    def _only_trace_paths(self, paths):
        return bool(paths) and all(
            is_trace_path(path)
            and not realization_projection.test_asset_change(self._root, path)
            and not PurePosixPath(path).is_relative_to(
                self.selection.control_relative
            )
            for path in paths
        )
