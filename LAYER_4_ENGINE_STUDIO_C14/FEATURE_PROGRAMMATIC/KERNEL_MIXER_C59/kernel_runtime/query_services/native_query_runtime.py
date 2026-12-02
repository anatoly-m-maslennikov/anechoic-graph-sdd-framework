"""Native Workbench query, projection, and persistence owner."""

from __future__ import annotations

import os
import signal
import threading
from collections.abc import Callable, Mapping
from contextlib import contextmanager
from pathlib import Path, PurePosixPath
from typing import Any

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    settings.journal.journal__shared import (
    journal_storage,
    validated_journal_root,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    sources.capture.native_capture_types import (
    NativeCapture,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    ManifestIdentity,
    NativeProjectSelection,
    RealizationOptions,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
)
from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from ...errors import WorkbenchUnavailableError
from ...native_query_projection import NativeQueryProjection
from ...native_query_rebuild import QUERY_TABLES, NativeQueryRebuild
from ...native_query_startup import NativeQueryStartup
from ...query_admission import is_duckdb_internal
from ...query_log import QueryLog
from ...query_store import QueryStore
from ...result_delivery import deliver, validate_delivery
from ...saved_queries import SavedQueryStore
from ...service_interface import ServiceInterface
from ...statements import select_statement
from ...watcher_change_log import WatcherChangeLog
from ...workspace import WorkspaceStore


@dataclass(
    config=ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True),
    frozen=True,
)
class NativeQueryInputs:
    """Trusted startup inputs from the compiled native Model."""

    validate_manifest: (
        Callable[[dict[str, object], str], ManifestIdentity] | None
    )
    relation_types: frozenset[str]
    inverses: Mapping[str, str]
    extension_directory: Path | None = None
    require_atom_state: bool = False
    require_atom_header: bool = False
    ticket_labels: tuple[str, ...] = ()
    require_manifest_summary: bool = False
    status_domains: dict[str, set[str]] | None = None
    model_generation: tuple[str, str, str] | None = None
    realization_options: RealizationOptions | None = None


class NativeQueryRuntime(
    NativeQueryProjection,
    NativeQueryRebuild,
    NativeQueryStartup,
    ServiceInterface,
):
    def __init__(
        self, selection: NativeProjectSelection, inputs: NativeQueryInputs
    ) -> None:
        self.selection = selection
        self._projection_selection = selection
        self._root = selection.root
        self._inputs = inputs
        self._store: QueryStore | None = None
        self._startup_complete = False
        self._capture: NativeCapture | None = None
        self._capture_epoch = 0
        self._archive_pending: tuple[str, ...] = ()
        self._realization_epoch = 0
        paths = selection.parameters.get("paths", {})
        if not isinstance(paths, dict):
            raise ValueError("Project Manifest paths must be a mapping")
        journal_root = paths.get(
            "journal_root",
            (selection.control_relative / "_journal").as_posix(),
        )
        journal_path = validated_journal_root(self._root, journal_root)
        if (
            journal_path.parts[0].startswith((".anechoic_", "_anechoic_"))
            and journal_path.parts[0] != selection.control_relative.name
        ):
            raise ValueError("Native Journal cannot use another records tree")
        self._journal_mode = journal_storage(selection.parameters)
        self._saved_queries = SavedQueryStore(
            self._root,
            journal_root=journal_path.as_posix(),
            journal_mode=self._journal_mode,
            read_journal_events=self._saved_journal_events,
        )
        self._workspaces = WorkspaceStore(self._root, transient_results=True)
        self._query_log = QueryLog(self._root)
        self._change_log = WatcherChangeLog(self._root)
        self._interface_lock = threading.RLock()
        self._watcher = None
        self._watch_pending: set[PurePosixPath] | None = set()
        self._watch_thread: threading.Thread | None = None
        self._watch_stop = threading.Event()
        self._analysis_lock = threading.Lock()
        self._analysis_thread = None
        self._analysis_process = None
        self._analysis_dirty = False
        self._realization_client: JsonLineClient | None = None
        self._realization_options: (
            tuple[
                tuple[str, ...] | None,
                tuple[str, ...],
                dict[str, tuple[str, ...]],
            ]
            | None
        ) = None

    def _lifecycle_atom_paths(self, effects) -> set[PurePosixPath] | None:
        changes = []
        for effect in effects:
            if not isinstance(effect, dict):
                return None
            operation, target = (
                effect.get("operation"),
                effect.get("target"),
            )
            if (
                operation not in ("create", "modify", "remove")
                or effect.get("state") != "known"
                or not isinstance(target, str)
                or not target
            ):
                return None
            path = PurePosixPath(target)
            if path.is_absolute() or ".." in path.parts:
                return None
            if effect.get("evidence") in (
                "directory",
                "directory created",
                "directory absent after removal",
            ):
                continue
            key = "old_path" if operation == "remove" else "new_path"
            changes.append({key: target})
        return self._atom_source_paths(changes)

    def _refresh_after_write(self, store: QueryStore, effects=None) -> None:
        try:
            paths = (
                self._lifecycle_atom_paths(effects)
                if effects is not None
                else None
            )
            if paths is None or paths:
                self._retain_capture(self._refresh_atom_sources(store, paths))
        except Exception:
            self._capture = None
            with store._lock:
                store._available = False
            raise

    @staticmethod
    @contextmanager
    def _transaction(store: QueryStore):
        connection = store._connection
        if not store._available:
            raise WorkbenchUnavailableError(
                "Workbench unavailable; restart required"
            )
        store._graph_registration_changed = False
        connection.execute("BEGIN TRANSACTION")
        try:
            yield
            connection.execute("COMMIT")
        except BaseException as error:
            if is_duckdb_internal(error):
                store._available = False
            try:
                connection.execute("ROLLBACK")
                if store._graph_registration_changed and store._available:
                    store._restore_graph_registration()
            except Exception:
                store._available = False
                raise
            if not store._available:
                raise WorkbenchUnavailableError(
                    "Workbench unavailable; restart required"
                ) from error
            raise

    def _start(self) -> None:
        self._owner()

    def _flush_lifecycle_changes(self) -> None:
        self._owner().sync_work_journal(self._root)

    def _saved_journal_events(self, author: str) -> list[object]:
        if self._store is None and self._journal_mode == "files":
            return []
        store = self._owner()
        store.sync_work_journal(self._root)
        return store.work_journal_events(author)

    def save_view(self, sql: str, name: str | None = None) -> dict[str, Any]:
        return self._saved_queries.save_view(sql, name)

    def load(self, reference: str) -> dict[str, Any]:
        return self._saved_queries.load(reference)

    def saved_list(self, limit: int = 20) -> dict[str, list[dict[str, Any]]]:
        return self._saved_queries.list(limit)

    def _owner(self) -> QueryStore:
        if self._store is None or self._capture is None:
            raise RuntimeError("Native query projection is unavailable")
        if not self._store._available:
            raise WorkbenchUnavailableError(
                "Workbench unavailable; restart required"
            )
        return self._store

    def status(self, *, include_health: bool = False) -> dict[str, Any]:
        if type(include_health) is not bool:
            raise ValueError("include_health must be a boolean")
        if not include_health:
            self._owner()
            return {"mode": "live_index"}
        store, capture = self._store, self._capture
        if store is not None and not store._available:
            return {
                "mode": "unavailable",
                "health": {
                    "state": "unavailable",
                    "error": {
                        "message": "Index unavailable. Restart required."
                    },
                },
            }
        if store is None or capture is None:
            return {
                "mode": "startup_snapshot",
                "health": {"state": "pending"},
            }
        issues = capture.ingestion_issues
        return {
            "mode": "live_index",
            "health": {"state": "ready"},
            "indexed_atom_count": len(capture.atoms),
            "archive_state": "pending"
            if self._archive_pending
            else "complete",
            "ingestion_issue_count": len(issues),
            "ingestion_issues": issues[:50],
        }

    def page(
        self,
        query_id: str,
        offset: int,
        page_size: int = 100,
        *,
        grid: object = None,
        preview: int | None = None,
        result_delivery: str = "file",
        result_format: str = "json_matrix",
    ) -> dict[str, Any]:
        validate_delivery(result_delivery, result_format)
        store = self._owner()
        store.prune_results()
        result = store.page(
            query_id,
            offset,
            page_size=page_size,
            grid=grid,
            preview=preview,
        )
        return deliver(
            store,
            self.selection.root,
            result,
            result_delivery,
            result_format,
        )

    def check(
        self, sql: str, cursor_position: int | None = None
    ) -> dict[str, Any]:
        result = self._owner().check(select_statement(sql, cursor_position))
        result.pop("sql", None)
        return result

    def schema(self) -> dict[str, Any]:
        tables = self._owner().schema()["tables"]
        return {
            "tables": {
                name: columns
                for name, columns in tables.items()
                if name in QUERY_TABLES
            }
        }

    def close(self) -> None:
        self._watch_stop.set()
        with self._analysis_lock:
            if self._analysis_process is not None:
                try:
                    os.killpg(self._analysis_process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            analysis = self._analysis_thread
        if analysis is not None:
            analysis.join()
        if isinstance(self._realization_client, JsonLineClient):
            self._realization_client.close()
        if self._watch_thread is not None:
            self._watch_thread.join()
            self._watch_thread = None
        if self._watcher is not None:
            self._watcher.close()
            self._watcher = None
        self._query_log.close()
        self._capture = None
        if self._store is not None:
            self._store.close()
            self._store = None
