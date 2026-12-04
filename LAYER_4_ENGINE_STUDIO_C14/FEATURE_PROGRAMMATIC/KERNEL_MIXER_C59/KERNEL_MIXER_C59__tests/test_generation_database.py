"""Build a closed generation while preserving the Python-owned journal."""

import os
import threading
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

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


def test_live_python_owner_produces_two_closed_isolated_generations(tmp_path):
    from ..kernel_query.query_database.generation_snapshot import (
        snapshot_generation,
    )

    database = tmp_path / "working.duckdb"
    project = tmp_path / "project.duckdb"
    _journal(project)
    owner = _owner(tmp_path, database)
    owner._journal_mode = "duckdb"
    with patch.object(
        native_query_startup, "migrate_project_database", return_value=project
    ):
        store = owner._open_store({"storage": "disk"})
        try:
            store._connection.execute(
                "CREATE TABLE generation_probe (value INTEGER)"
            )
            store._connection.execute(
                "INSERT INTO generation_probe VALUES (41)"
            )
            first = snapshot_generation(store)
            old = duckdb.connect(first["path"], read_only=True)
            try:
                store._connection.execute(
                    "INSERT INTO generation_probe VALUES (42)"
                )
                second = snapshot_generation(store)
                new = duckdb.connect(second["path"], read_only=True)
                try:
                    assert old.execute(
                        "SELECT value FROM generation_probe ORDER BY value"
                    ).fetchall() == [(41,)]
                    assert new.execute(
                        "SELECT value FROM generation_probe ORDER BY value"
                    ).fetchall() == [(41,), (42,)]
                    assert old.execute(
                        "SELECT record_id FROM ops.work_journal"
                    ).fetchall() == [("id",)]
                    assert new.execute(
                        "SELECT record_id FROM ops.work_journal"
                    ).fetchall() == [("id",)]
                    assert first["inode"] != second["inode"]
                    assert len(first["sha256"]) == len(second["sha256"]) == 64
                finally:
                    new.close()
            finally:
                old.close()
        finally:
            store.close(finalize_generation=True)


def test_unavailable_writer_cannot_publish_generation(tmp_path):
    from ..kernel_query.query_database.generation_snapshot import (
        snapshot_generation,
    )

    database = tmp_path / "working.duckdb"
    owner = _owner(tmp_path, database)
    with (
        patch.object(
            native_query_startup,
            "migrate_project_database",
            return_value=tmp_path / "project.duckdb",
        ),
        patch.object(
            native_query_startup,
            "pending_database_journal",
            return_value=False,
        ),
    ):
        store = owner._open_store({"storage": "disk"})
        try:
            store._available = False
            with pytest.raises(ValueError, match="unavailable"):
                snapshot_generation(store)
            assert not list(tmp_path.glob("generation-*.duckdb"))
        finally:
            store.close(finalize_generation=True)


def test_replaced_working_file_cannot_publish_generation(tmp_path):
    from ..kernel_query.query_database.generation_snapshot import (
        snapshot_generation,
    )

    database = tmp_path / "working.duckdb"
    owner = _owner(tmp_path, database)
    with (
        patch.object(
            native_query_startup,
            "migrate_project_database",
            return_value=tmp_path / "project.duckdb",
        ),
        patch.object(
            native_query_startup,
            "pending_database_journal",
            return_value=False,
        ),
    ):
        store = owner._open_store({"storage": "disk"})
        try:
            database.rename(tmp_path / "displaced.duckdb")
            database.write_bytes(b"foreign")
            with pytest.raises(ValueError, match="identity changed"):
                snapshot_generation(store)
            assert not list(tmp_path.glob("generation-*.duckdb"))
            assert database.read_bytes() == b"foreign"
        finally:
            store.close(finalize_generation=True)


def test_closed_snapshot_receipt_binds_its_source_basis(tmp_path):
    from ..kernel_query.query_database.generation_snapshot import (
        snapshot_generation,
    )

    database = tmp_path / "working.duckdb"
    project = tmp_path / "project.duckdb"
    _journal(project)
    owner = _owner(tmp_path, database)
    owner._journal_mode = "duckdb"
    with patch.object(
        native_query_startup, "migrate_project_database", return_value=project
    ):
        store = owner._open_store({"storage": "disk"})
        try:
            store._connection.execute("CREATE SCHEMA IF NOT EXISTS int")
            store._connection.execute(
                "CREATE TABLE int.fixture_basis (instance_id VARCHAR, source_generation VARCHAR)"
            )
            store._connection.execute(
                "CREATE OR REPLACE VIEW int.formal_committed_basis AS SELECT * FROM int.fixture_basis"
            )
            store._connection.execute(
                "INSERT INTO int.fixture_basis VALUES ('p', 'basis-1')"
            )
            receipt = snapshot_generation(store, instance_id="p")
            store._connection.execute(
                "UPDATE int.fixture_basis SET source_generation = 'basis-2'"
            )
            read = duckdb.connect(receipt["path"], read_only=True)
            try:
                assert read.execute(
                    "SELECT source_generation FROM int.formal_committed_basis"
                ).fetchone() == (receipt["source_generation"],)
                assert receipt["source_generation"] == "basis-1"
            finally:
                read.close()
            with pytest.raises(ValueError, match="basis is unavailable"):
                snapshot_generation(store, instance_id="different")
        finally:
            store.close(finalize_generation=True)


def test_history_refusal_precedes_snapshot_creation(tmp_path, monkeypatch):
    from ..kernel_query.query_database import query_database__shared
    from ..kernel_runtime.query_services import native_query_runtime

    owner = native_query_runtime.NativeQueryRuntime.__new__(
        native_query_runtime.NativeQueryRuntime
    )
    structure = tmp_path / "structure"
    structure.write_bytes(b"structure")
    owner._generation_database = tmp_path / "database"
    owner._interface_lock = threading.RLock()
    owner._capture = object()
    owner._archive_pending = ()
    owner._projection_selection = SimpleNamespace(
        structure_snapshot=structure, root=tmp_path, instance_id="instance"
    )
    owner._inputs = SimpleNamespace(model_generation=("model",))
    owner._query_log = SimpleNamespace(
        engine_directory=lambda: (_ for _ in ()).throw(
            ValueError("history unavailable")
        )
    )
    monkeypatch.setattr(native_query_runtime, "ReadContext", lambda **_: None)
    monkeypatch.setattr(
        native_query_runtime, "check_native_manifest", lambda *_: None
    )
    invoked = []
    monkeypatch.setattr(
        query_database__shared,
        "snapshot_generation",
        lambda *_args, **_kwargs: invoked.append(True),
    )
    with pytest.raises(ValueError, match="history unavailable"):
        owner.snapshot_generation()
    assert invoked == []
