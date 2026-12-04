"""Keep generation queries within the admitted read surface."""

from pathlib import Path
from hashlib import sha256
import asyncio
from contextlib import contextmanager
import json
from threading import RLock
from unittest.mock import Mock

import pytest

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import KernelReadError
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
    _selected_workbench as selected,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)


def test_query_generation_routes_only_admitted_reads(monkeypatch):
    reader = Mock()
    reader.operation.return_value = {"rows": [[1]]}
    opened = Mock(return_value=reader)
    monkeypatch.setattr(selected, "open_read", opened)
    owner = Mock(socket=Path("/tmp/private/socket"), instance="project")
    credential = object()
    assert selected.query_generation_operation(
        owner, credential, "run", ["SELECT 1"], {}
    ) == {"rows": [[1]]}
    opened.assert_called_once_with(
        owner.socket, owner.instance, credential=credential
    )
    reader.operation.assert_called_once_with("run", ["SELECT 1"], {})
    with pytest.raises(WorkbenchUnavailableError):
        selected.query_generation_operation(
            owner, credential, "run", ["SELECT 1"], {"save": True}
        )
    assert reader.operation.call_count == 1


def test_query_generation_preserves_error_class_without_replay(monkeypatch):
    reader = Mock()
    reader.operation.side_effect = KernelReadError(
        "invalid SQL", code="query_error"
    )
    monkeypatch.setattr(selected, "open_read", lambda *args, **kwargs: reader)
    owner = Mock(socket=Path("/tmp/private/socket"), instance="project")
    with pytest.raises(RuntimeError, match="invalid SQL") as error:
        selected.query_generation_operation(
            owner, object(), "check", ["bad"], {}
        )
    assert type(error.value).__name__ == "QueryExecutionError"
    assert reader.operation.call_count == 1


def test_generation_uses_confirmed_current_model_and_fences_project_drift(
    monkeypatch, tmp_path
):
    from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
        _query_generation_launch as launch,
    )

    structure = tmp_path / "structure"
    structure.write_bytes(b"new structure")
    database = tmp_path / "generation.duckdb"
    database.write_bytes(b"completed generation")
    stat = database.stat()
    selection = Mock(
        instance_id="id", root=tmp_path, manifest_sha256="manifest"
    )
    binding = Mock(selection=selection, model_pin=("old", "old", "old"))
    producer = Mock(
        _admitted=selection,
        _model_pin=("new", "new", "new"),
        lifecycle_snapshot=structure,
        database_socket=tmp_path / "producer.sock",
    )
    history = (
        tmp_path / ".anechoic_runtime" / "iwe_console" / "query_log" / "duckdb"
    )
    history.mkdir(parents=True, mode=0o700)
    receipt = {
        "history_directory": str(history),
        "instance_id": "id",
        "project_root": str(tmp_path),
        "manifest_sha256": "manifest",
        "model_pin": ["new"] * 3,
        "structure_sha256": sha256(structure.read_bytes()).hexdigest(),
        "source_generation": "17d47d06-dc76-4d44-a0da-f30d545668b1",
        "path": str(database),
        "device": stat.st_dev,
        "inode": stat.st_ino,
        "size": stat.st_size,
        "sha256": sha256(database.read_bytes()).hexdigest(),
    }
    producer.write_request = Mock(return_value=receipt)
    monkeypatch.setenv("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY", str(tmp_path))
    monkeypatch.setattr(
        launch, "_executable", lambda: Path("/private/bin/c115")
    )
    spawn = Mock(return_value=Mock())
    monkeypatch.setattr(launch.subprocess, "Popen", spawn)
    generation = launch.QueryGeneration(producer, binding)
    assert generation.scope == ("id", str(tmp_path), "manifest")
    assert spawn.call_args.kwargs["env"]["ANECHOIC_C115_QUERY_LOG_DIR"] == str(
        history
    )
    receipt["model_pin"] = ["wrong"] * 3
    with pytest.raises(WorkbenchUnavailableError, match="model_pin"):
        launch.QueryGeneration(producer, binding)
    producer._admitted = Mock(
        instance_id="id", root=tmp_path, manifest_sha256="other"
    )
    with pytest.raises(
        WorkbenchUnavailableError, match="Project binding changed"
    ):
        launch.QueryGeneration(producer, binding)
    spawn.assert_called_once()


def test_lifecycle_uses_active_scoped_catalog_lease(monkeypatch, tmp_path):
    from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
        backend_tool_api,
    )

    credential = Mock(component="C111", instance_id="id")
    generation = Mock(
        socket=tmp_path / "query.sock", catalog_credential=credential
    )
    states = []

    class QueryOwner:
        @contextmanager
        def lifecycle_generation(self):
            states.append("acquired")
            try:
                yield generation
            finally:
                states.append("released")

    selection = Mock(
        root=tmp_path,
        host_root=None,
        control_root=tmp_path,
        manifest_path=tmp_path / "manifest",
        project_prefix="AN",
        manifest_sha256="digest",
        instance_id="id",
    )
    owner = Mock(
        _interface_lock=RLock(),
        _query_owner=QueryOwner(),
        typed_publication=False,
        selection=selection,
    )
    api = object.__new__(backend_tool_api.BackendToolAPI)
    api._owner, api._selection, api._database_socket = (
        owner,
        selection,
        tmp_path / "producer.sock",
    )
    invoke = Mock(return_value={"result": {"value": {"status": "completed"}}})
    monkeypatch.setattr(backend_tool_api, "invoke_lifecycle_sync", invoke)
    response = asyncio.run(
        api._direct_lifecycle(
            "atom_lifecycle_create_draft",
            {
                "arguments": {},
                "public_base_url": None,
                "asserted_project_root": None,
            },
        )
    )
    assert (
        json.loads(response.body)["result"]["value"]["status"] == "completed"
    )
    assert invoke.call_args.args[2] == generation.socket
    assert invoke.call_args.kwargs["database_grant"] is credential
    assert states == ["acquired", "released"]
