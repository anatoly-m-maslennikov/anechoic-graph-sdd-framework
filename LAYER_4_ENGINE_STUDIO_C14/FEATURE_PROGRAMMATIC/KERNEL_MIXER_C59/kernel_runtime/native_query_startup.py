"""Open and publish the native query runtime before serving requests."""

from __future__ import annotations

import sys
import threading

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    settings.journal.journal__shared import (
    pending_database_journal,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    settings.project.project__shared import (
    migrate_project_database,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    REALIZATION_PROJECTION_MODULE,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
)

from .. import realization_projection
from ..component_projection import _write_component_seeds
from ..errors import WorkbenchUnavailableError
from ..import_cache import clear_import_sources
from ..import_tables import remove_imports
from ..query_store import QueryStore
from ..spec_trace import remove_native_traces

_STORE_OPTIONS = (
    "result_ttl_seconds",
    "schema_mode",
    "inline_result_limit_kib",
)


class NativeQueryStartup:
    def _open_store(self, workbench: dict) -> QueryStore:
        from duckdb import IOException

        storage = workbench.get("storage", "disk")
        if storage not in ("disk", "memory"):
            raise ValueError(
                "Project Manifest runtime.iwe_console.storage must be disk or memory"
            )
        options = {
            key: workbench[key] for key in _STORE_OPTIONS if key in workbench
        }
        generation = getattr(self, "_generation_database", None)
        live = getattr(self, "_live_database", None)
        if live is None:
            project_path = migrate_project_database(self._root)
        else:
            if generation is not None or storage != "disk":
                raise ValueError("Live Project storage requires one disk database")
            project_path, _ = live
        path = generation or project_path
        try:
            journal_disk = (
                self._journal_mode == "duckdb"
                or pending_database_journal(self._root)
            )
            journal_path = (
                project_path
                if journal_disk
                or (
                    (generation is not None or storage == "memory")
                    and project_path.is_file()
                )
                else None
            )
            store = QueryStore(
                extension_directory=self._inputs.extension_directory,
                database_path=path
                if storage == "disk" or generation
                else None,
                journal_path=journal_path,
                journal_disk=journal_disk,
                native=True,
                **({"project_connection": live[1]} if live is not None else {}),
                **options,
            )
            if generation is not None:
                try:
                    info = generation.lstat()
                    if generation.is_symlink() or not generation.is_file():
                        raise ValueError("Working generation is unavailable")
                    store._generation_identity = (info.st_dev, info.st_ino)
                except BaseException:
                    store.close()
                    raise
            return store
        except IOException as error:
            if "Could not set lock on file" in str(error):
                raise WorkbenchUnavailableError(
                    "This Project is already open. "
                    "Connect to its HTTP server if available."
                ) from error
            raise

    def _workbench_options(self):
        runtime = self.selection.parameters.get("runtime", {})
        workbench = (
            runtime.get("iwe_console", runtime.get("workbench", {}))
            if isinstance(runtime, dict)
            else None
        )
        if not isinstance(workbench, dict):
            raise ValueError(
                "Project Manifest runtime.iwe_console must be a mapping"
            )
        return workbench

    def prepare_database(self):
        self._store = self._open_store(self._workbench_options())

    def startup_graph_basis(self):
        store = self._store
        options = self._inputs.realization_options
        if store is None or self._capture is not None:
            raise ValueError("Startup source basis is unavailable")
        return {
            "graph": realization_projection.graph_command(
                self.selection,
                options,
                lambda: realization_projection.source_basis(store),
                lambda: realization_projection.hash_basis(store),
                defer_analysis=bool(
                    self._inputs.model_generation
                    and self.selection.structure_snapshot
                ),
            )
            if options is not None
            else None,
            "defer_archives": not store._initialized,
        }

    def start(
        self,
        *,
        local_watcher: bool = True,
        capture=None,
        graph_input=None,
        generation=None,
        selection=None,
    ) -> None:
        store = self._store
        try:
            workbench = self._workbench_options()
            self._realization_options = (
                self._import_options(workbench)
                if local_watcher
                else self._inputs.realization_options
            )
            if self._realization_options is not None and local_watcher:
                self._realization_client = JsonLineClient(
                    REALIZATION_PROJECTION_MODULE,
                    str(self._root),
                    name="Realization Graph",
                )
            if not local_watcher and (
                capture is None
                or (
                    self._realization_options is not None
                    and graph_input is None
                )
            ):
                raise ValueError(
                    "The Backend must supply startup source facts"
                )
            if store is None:
                store = self._open_store(workbench)
            store.sync_work_journal(self._root)
            if local_watcher:
                self._start_local_watcher()
            self._retain_capture(
                self._startup_projection(
                    store, capture, graph_input, generation, selection
                )
            )
            self._start_change_tracking(store, local_watcher)
        except BaseException as error:
            print(f"Native Workbench startup failed: {error}", file=sys.stderr)
            if isinstance(self._realization_client, JsonLineClient):
                self._realization_client.close()
                self._realization_client = None
            if self._watcher is not None:
                self._watcher.close()
                self._watcher = None
            self._store = None
            self._capture = None
            if store is not None:
                store.close()
            raise
        self._store = store
        self._startup_complete = True
        if local_watcher:
            self._schedule_analysis()

    def _start_local_watcher(self):
        from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.watch.watch__shared import (
            watch_project,
        )

        self._watcher = watch_project(
            self.selection,
            self.selection.structure_snapshot,
            realization=self._realization_options is not None,
        )

    def _startup_projection(
        self, store, capture, graph_input, generation=None, selection=None
    ):
        from .formal_rebuild_store import (
            create_formal_rebuild_store,
            create_formal_source_view,
        )
        from .lifecycle_catalog import (
            publish_lifecycle_catalog,
            save_restart_selection,
        )

        prepared = None
        if self._realization_options is not None:
            prepared = (
                graph_input(store)
                if graph_input is not None
                else self._prepare_realization(store)
            )

        def finish(graph, capture) -> None:
            bindings = None
            if prepared is None:
                remove_imports(
                    store._connection,
                    graph,
                    mark_graph_changed=store.mark_graph_registration_changed,
                )
                clear_import_sources(store._connection)
                remove_native_traces(store._connection)
            else:
                bindings = realization_projection.publish(
                    store,
                    graph,
                    prepared,
                    selection=self.selection,
                    model_pin=self._inputs.model_generation,
                )
            self._publish_realization_metadata(store, capture, bindings)
            publish_lifecycle_catalog(
                store._connection,
                self._inputs.model_generation,
                self.selection,
            )
            if (
                self._inputs.model_generation is not None
                and self.selection.structure_snapshot is not None
            ):
                save_restart_selection(store._connection, self.selection)

        def initialize_formal_store():
            if capture is not None:
                create_formal_rebuild_store(store._connection)
                create_formal_source_view(store._connection)

        return self._project(
            store,
            capture=capture,
            use_retained=True,
            selection=selection,
            before_commit=finish,
            stage_scope={"generation": generation},
            after_stage=initialize_formal_store,
        )

    def _start_change_tracking(self, store, local_watcher):
        rows = self._watcher_batches.verified_rows()
        self._watcher_batches.note_mirror()
        store.sync_change_log(
            self._change_log, initialize=True, verified_rows=rows
        )
        store.record_query_attempts(
            self._query_log.bind(
                lambda record: store.record_query_attempts([record])
            )
        )
        self._workspaces.clear_transient_results()
        if not local_watcher:
            return
        self._watch_thread = threading.Thread(
            target=self._watch_sources,
            args=(store,),
            name="native-source-watcher",
            daemon=True,
        )
        self._watch_thread.start()

    def _watch_sources(self, store: QueryStore) -> None:
        assert self._watcher is not None
        while not self._watch_stop.is_set() and store._available:
            batch = self._watcher.changes(timeout=0.1)
            self._sync_journal(store)
            if batch:
                with self._interface_lock:
                    if self._watch_stop.is_set() or not store._available:
                        break
                    self._apply_source_events(store, batch)

    def source_events(self, batch):
        store = self._owner()
        self._sync_journal(store)
        if batch and store._available and self._realization_options is None:
            self._watch_structure_snapshot(store, batch)
        return {"accepted": True}

    def _sync_journal(self, store):
        if self._journal_mode == "duckdb":
            try:
                store.sync_work_journal(self._root)
            except Exception as error:
                print(
                    f"Native Work Journal refresh failed: {error}",
                    file=sys.stderr,
                )

    def _apply_source_events(self, store: QueryStore, batch):
        self._watch_pending = self._watch_atom_changes(
            store, batch, self._watch_pending
        )
        if store._available:
            self._apply_graph_events(store, batch)

    def _apply_graph_events(self, store, batch):
        if self._realization_options is None:
            self._watch_structure_snapshot(store, batch)
        else:
            self._watch_realization_changes(store, batch)

    def _watch_structure_snapshot(self, store: QueryStore, batch) -> None:
        from .lifecycle_catalog import publish_lifecycle_catalog

        snapshot = self.selection.structure_snapshot
        if snapshot is None:
            return
        relative = snapshot.relative_to(self._root).as_posix()
        if any(
            relative in (change.get("old_path"), change.get("new_path"))
            for change in batch
        ):

            def publish():
                with self._transaction(store):
                    _write_component_seeds(store._connection, self.selection)
                    publish_lifecycle_catalog(
                        store._connection,
                        self._inputs.model_generation,
                        self.selection,
                    )
                    staged = store.prepare_result_rebuild(
                        tables={
                            "component_seeds",
                            "int_lifecycle_generation",
                            "mrt_project_structure",
                        }
                    )
                self._finish_graph_results(store, staged)

            try:
                with store._lock:
                    store._result_sessions.publish(publish)
            except Exception as error:
                print(f"Structure refresh failed: {error}", file=sys.stderr)
