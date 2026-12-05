"""Build a closed generation while preserving the Python-owned journal."""

import os
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import duckdb
import pytest

from ..kernel_runtime.kernel_runtime__shared import native_query_startup
from ..kernel_runtime.native_query_startup import NativeQueryStartup
from ..kernel_services.service_interface import ServiceInterface
from ..workspace import WorkspaceStore


def _owner(root, database):
    owner = NativeQueryStartup()
    owner._root = root
    owner._generation_database = database
    owner._journal_mode = "files"
    owner._inputs = SimpleNamespace(
        extension_directory=Path(
            os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"]
        )
    )
    return owner


def test_python_workspace_owns_generation_result_metadata(tmp_path):
    owner = ServiceInterface()
    owner._interface_lock = threading.RLock()
    owner._workspaces = WorkspaceStore(tmp_path, transient_results=True)
    owner._log_attempt = lambda *_: None
    opened = owner._workspaces.open("session")
    workspace_id, view_id = opened["workspace_id"], opened["active_view_id"]
    owner._workspaces.update(workspace_id, view_id, "SELECT 1", 0, None)
    args = {"workspace_id": workspace_id, "view_id": view_id}
    prepared = owner.prepare_generation_view_run(args)
    assert prepared["prior"] is None and prepared["sql"] == "SELECT 1"
    metadata = {
        "status": "success",
        "error": None,
        "query_id": "result",
        "row_count": 1,
        "column_count": 1,
    }
    finished = owner.finish_generation_view_run(prepared, metadata, {})
    assert finished["query_id"] == "result"
    fetch = owner.prepare_generation_view_fetch(args)
    assert fetch["query_id"] == "result" and fetch["offset"] == 0
    owner._workspaces.create(workspace_id, "last", None)
    removed = owner.remove_generation_view(args)
    assert removed["prior"] == "result"


def _journal(path):
    connection = duckdb.connect(str(path))
    try:
        connection.execute(
            "CREATE TABLE work_journal (record_id VARCHAR PRIMARY KEY, "
            "position BIGINT NOT NULL, author VARCHAR NOT NULL, "
            "local_date VARCHAR NOT NULL, event JSON NOT NULL)"
        )
        connection.execute(
            "INSERT INTO work_journal VALUES ('id', 1, 'owner', '2026-01-01', '{}')"
        )
    finally:
        connection.close()


def test_private_generation_is_closed_and_readable(tmp_path):
    database = tmp_path / "generation.duckdb"
    project = tmp_path / "project.duckdb"
    owner = _owner(tmp_path, database)
    with (
        patch.object(
            native_query_startup,
            "migrate_project_database",
            return_value=project,
        ),
        patch.object(
            native_query_startup,
            "pending_database_journal",
            return_value=False,
        ),
    ):
        store = owner._open_store({"storage": "memory"})
        try:
            store._connection.execute(
                "CREATE TABLE generation_probe (value INTEGER)"
            )
            store._connection.execute(
                "INSERT INTO generation_probe VALUES (41)"
            )
        finally:
            store.close(finalize_generation=True)
    assert not project.exists()
    connection = duckdb.connect(str(database), read_only=True)
    try:
        assert connection.execute(
            "SELECT value FROM generation_probe"
        ).fetchall() == [(41,)]
        with pytest.raises(duckdb.InvalidInputException):
            connection.execute("INSERT INTO generation_probe VALUES (42)")
    finally:
        connection.close()


@pytest.mark.parametrize("journal_mode", ["files", "duckdb"])
def test_generation_snapshots_disk_journal_without_moving_ownership(
    tmp_path, journal_mode
):
    database = tmp_path / "generation.duckdb"
    project = tmp_path / "project.duckdb"
    _journal(project)
    owner = _owner(tmp_path, database)
    owner._journal_mode = journal_mode
    with (
        patch.object(
            native_query_startup,
            "migrate_project_database",
            return_value=project,
        ),
        patch.object(
            native_query_startup,
            "pending_database_journal",
            return_value=False,
        ),
    ):
        store = owner._open_store({"storage": "disk"})
        store.close(finalize_generation=True)
    for path in (project, database):
        connection = duckdb.connect(str(path), read_only=True)
        try:
            assert connection.execute(
                "SELECT record_id, position FROM main.work_journal"
            ).fetchall() == [("id", 1)]
            if path == database:
                assert connection.execute(
                    "SELECT record_id FROM ops.work_journal"
                ).fetchall() == [("id",)]
        finally:
            connection.close()


def test_generation_journal_snapshot_failure_closes_the_owner(tmp_path):
    database = tmp_path / "generation.duckdb"
    project = tmp_path / "project.duckdb"
    _journal(project)
    owner = _owner(tmp_path, database)
    owner._journal_mode = "duckdb"
    with patch.object(
        native_query_startup, "migrate_project_database", return_value=project
    ):
        store = owner._open_store({"storage": "disk"})
        with patch.object(
            store,
            "_snapshot_generation_journal",
            side_effect=RuntimeError("snapshot failed"),
        ):
            with pytest.raises(RuntimeError, match="snapshot failed"):
                store.close(finalize_generation=True)
    connection = duckdb.connect(str(database), read_only=True)
    connection.close()
    connection = duckdb.connect(str(project), read_only=True)
    try:
        assert connection.execute(
            "SELECT record_id FROM work_journal"
        ).fetchall() == [("id",)]
    finally:
        connection.close()
