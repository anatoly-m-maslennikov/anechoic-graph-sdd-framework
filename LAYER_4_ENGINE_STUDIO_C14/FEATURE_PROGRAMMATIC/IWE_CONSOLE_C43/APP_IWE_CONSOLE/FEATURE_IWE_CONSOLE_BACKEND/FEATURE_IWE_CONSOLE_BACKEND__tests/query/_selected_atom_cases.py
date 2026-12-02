"""Exercise selected Workbench publication through the owned fixtures."""

import asyncio
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path
from time import monotonic, sleep
import httpx2
import pytest
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_READER.atom_file_reader__pub import (
    AtomReference,
)
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import (
    KernelReadError,
    open_read,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client import (
    kernel_client,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__tests.query._selected_publication_fixtures import (
    _carrier,
    _catalog_reader,
    _creation,
    _lookup,
    _project,
    _public_workbench,
)


def selected_and_default_route_real_c111_status_change(
    tmp_path, sealed, monkeypatch
):
    results = []
    for kernel in ("Current", "C115"):
        if kernel == "Current":
            monkeypatch.delenv("ANECHOIC_DATABASE_KERNEL", raising=False)
        else:
            monkeypatch.setenv("ANECHOIC_DATABASE_KERNEL", kernel)
        control, args = _project(tmp_path / kernel, sealed)
        source = _carrier(control, 2)

        async def invoke():
            async with _public_workbench(args) as client:
                response = await client.post(
                    "/",
                    json={
                        "name": "atom_lifecycle_change_atom_status",
                        "arguments": {
                            "atom_id": "AN-S-2",
                            "target_status": "archived",
                        },
                        "session_id": None,
                        "public_base_url": None,
                    },
                )
                assert response.status_code == 200, response.text
                return response.json()["result"]["value"]

        value = asyncio.run(invoke())
        assert value["status"] == "completed"
        assert not source.exists()
        assert (
            Path(args.project_root) / value["source"]["saved"]["path"]
        ).is_file()
        results.append(value["source"])
        if kernel == "C115":
            publication = value["publication"]
            assert publication["state"] == "published"
            assert publication["accepted"] is True
            assert publication["atom_epoch"] > 1
            assert [item["operation"] for item in value["effects"]] == [
                "remove",
                "create",
            ]
    assert results[0] == results[1]


def commit_refusal_preserves_reads_and_retries_on_fresh_basis(
    tmp_path, sealed, monkeypatch
):
    """Check refusal and retry through the owned fixture server socket."""
    monkeypatch.setenv("ANECHOIC_DATABASE_KERNEL", "C115")
    root = tmp_path / "first"
    control, args = _project(root, sealed)
    _, foreign = _project(tmp_path / "second", sealed)
    with ExitStack() as stack:
        owner = stack.enter_context(kernel_client(args))
        other = stack.enter_context(kernel_client(foreign))
        reader = _catalog_reader(owner)
        generation = reader.lifecycle_catalog()[0][0]
        other_reader = _catalog_reader(other)
        other_generation = other_reader.lifecycle_catalog()[0][0]
        _check_selected_catalog_isolation(owner, other, foreign, reader)
        _check_atom_refusal_and_retry(
            owner,
            root,
            control,
            reader,
            generation,
            other_reader,
            other_generation,
        )
        _check_stale_atom_basis(
            owner, root, control, reader, generation, monkeypatch
        )
        watched = _carrier(control, 6)
        deadline = monotonic() + 30
        while not (rows := _lookup(reader, generation, 6)):
            assert monotonic() < deadline, (
                "Rust watcher did not publish the Atom"
            )
            sleep(0.1)
        assert rows == [[generation, watched.relative_to(root).as_posix()]]


def _check_selected_catalog_isolation(owner, other, foreign, reader):
    cross_project = open_read(
        other.database_socket,
        foreign.instance_id,
        credential=replace(
            other.lifecycle_catalog_grant,
            token=owner.lifecycle_catalog_grant.token,
        ),
    )
    with pytest.raises(KernelReadError) as denied:
        cross_project.lifecycle_catalog()
    assert denied.value.code == "database_grant_denied"
    assert not hasattr(reader, "select")
    assert not hasattr(reader, "atom_basis")

    with httpx2.Client(
        transport=httpx2.HTTPTransport(uds=str(owner.database_socket)),
        base_url="http://anechoic-kernel",
        trust_env=False,
        timeout=4,
    ) as http:
        response = http.post(
            "/database/read",
            json={
                "instance_id": owner.selection.instance_id,
                "sql": "SELECT 1",
            },
            headers={
                "X-Anechoic-Component": "C111",
                "Authorization": f"Bearer {owner.lifecycle_catalog_grant.token}",
            },
        )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "database_grant_denied"


def _check_atom_refusal_and_retry(
    owner, root, control, reader, generation, other_reader, other_generation
):
    with owner._interface_lock:
        owner.complete_startup_archive()
        assert reader.lifecycle_atom_path(
            generation, AtomReference("AN-S-3", 1, False)
        )
        assert owner._publish_watched_atoms([], full=True)["accepted"]
        valid = _carrier(control, 4)
        bad = _carrier(control, 5, bad_timestamp=True)
        batch = [_creation(root, path) for path in (valid, bad)]
        with pytest.raises(WorkbenchUnavailableError) as refusal:
            owner.source_events(batch, atom_source=True)
        receipt = refusal.value.__cause__.receipt
        assert receipt["code"] == "value_error"
        assert receipt["scope"] == sorted(
            path.relative_to(root).as_posix() for path in (valid, bad)
        )
        assert receipt["message"] == "Unsupported public Atom field value"
        assert not _lookup(reader, generation, 4)
        assert not _lookup(reader, generation, 5)
        assert not _lookup(other_reader, other_generation, 4)
        assert valid.is_file() and bad.is_file()
        _carrier(control, 5)
        retried = owner.publish_pending_atoms()
        assert retried["generation"] != receipt["generation"]
        assert retried["catalog_generation"] == generation
        assert _lookup(reader, generation, 4)
        assert _lookup(reader, generation, 5)
        assert not _lookup(other_reader, other_generation, 5)


def _check_stale_atom_basis(
    owner, root, control, reader, generation, monkeypatch
):
    with owner._interface_lock:
        first = _carrier(control, 7)
        second = _carrier(control, 8)
        basis_reader = owner._publication._basis
        original = basis_reader.atom_basis
        read_epochs = []

        def advance_after_first_read(scope):
            basis = original(scope)
            read_epochs.append(basis["atom_epoch"])
            if len(read_epochs) == 1:
                m.setattr(basis_reader, "atom_basis", original)
                try:
                    owner._publish_watched_atoms([_creation(root, second)])
                finally:
                    m.setattr(
                        basis_reader,
                        "atom_basis",
                        advance_after_first_read,
                    )
            return basis

        with monkeypatch.context() as m:
            m.setattr(basis_reader, "atom_basis", advance_after_first_read)
            retried = owner.publish_pending_atoms([_creation(root, first)])
        assert read_epochs == [
            retried["atom_epoch"] - 2,
            retried["atom_epoch"] - 1,
        ]
        assert _lookup(reader, generation, 7)
        assert _lookup(reader, generation, 8)
