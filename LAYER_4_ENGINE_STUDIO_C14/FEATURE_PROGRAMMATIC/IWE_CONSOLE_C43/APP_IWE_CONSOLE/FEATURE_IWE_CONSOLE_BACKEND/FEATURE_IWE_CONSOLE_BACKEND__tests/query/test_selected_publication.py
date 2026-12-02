"""Qualify C45 publication against the sealed C115 process over its UDS."""

from contextlib import ExitStack
from hashlib import sha256
import os
from pathlib import Path
from time import monotonic, sleep
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_READER.atom_file_reader__pub import (
    AtomReference,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub import (
    DatabaseGrant,
    KernelRead,
    KernelReadError,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    _instance_id,
    select_project,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client import (
    kernel_client,
    reviewed_native_model,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.lifecycle_publication import (
    complete_direct_lifecycle,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.backend_client import (
    backend_client,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)


@pytest.fixture
def sealed(monkeypatch):
    paths = [
        os.environ.get(name)
        for name in (
            "C115_TYPED_SPECIMEN",
            "ANECHOIC_C115_BINARY",
            "ANECHOIC_ATOM_WATCHER",
            "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY",
        )
    ]
    if not all(paths):
        pytest.skip(
            "Supply the sealed C115 specimen, binary, watcher and DuckPGQ"
        )
    specimen, binary, _, _ = map(Path, paths)
    assert sha256(binary.read_bytes()).hexdigest() == (
        "5bad1abd3cdc287cf51af349a333c6a54304c12e256984dd1dd2c3f73e3aea48"
    )
    ledger = (specimen / "sha256.txt").read_bytes()
    assert sha256(ledger).hexdigest() == (
        "73881699ef69d9a7a3862dd34a0ea3ec694aaca8528b46b007b22f0610611e2f"
    )
    for line in ledger.decode().splitlines():
        digest, name = line.split(maxsplit=1)
        assert sha256((specimen / name).read_bytes()).hexdigest() == digest
    monkeypatch.setenv("ANECHOIC_ATOM_INGEST", "python")
    return specimen


def _project(root, sealed):
    control = root / "_anechoic_example"
    control.mkdir(parents=True)
    manifest = control / "AN-S-1-PROJECT_MANIFEST--manifest.md"
    manifest.write_bytes((sealed / "manifest.md").read_bytes())
    archive = control / "09_archived" / "AN-S-3@1-archived--record.md"
    archive.parent.mkdir()
    archive.write_bytes((sealed / "archived.md").read_bytes())
    return control, SimpleNamespace(
        project_root=str(root),
        control_root=control.name,
        instance_id=_instance_id(root, Path(control.name)),
        host_project_root=None,
        manifest_sha256=sha256(manifest.read_bytes()).hexdigest(),
        default_workbench_storage="memory",
        default_journal_storage="files",
    )


def _carrier(control, number, *, bad_timestamp=False):
    filename = f"AN-S-{number}-DES-SOLUTION--link.md"
    path = control / filename
    stamp = "2026-11-19T00:00:00Z"
    stamp = stamp if bad_timestamp else repr(stamp)
    path.write_text(
        f"""---
atom_family: SPEC
atom_id: AN-S-{number}
container: {{component: C00}}
tier: 2
context: {{template: solution, lens: DES}}
state: {{status: active, version: 1, updated_at: {stamp}}}
relations: {{REFERENCES: [AN-S-1]}}
---

## Summary

Link
""",
        encoding="utf-8",
    )
    return path


def _catalog_reader(owner):
    return KernelRead(
        owner.database_socket,
        owner.selection.instance_id,
        grant=owner.lifecycle_catalog_grant,
        timeout=4,
    )


def _lookup(reader, generation, number):
    return reader.lifecycle_atom_path(
        generation, AtomReference(f"AN-S-{number}", None, False)
    )


def _creation(root, path):
    return {
        "operation": "create",
        "old_path": None,
        "new_path": path.relative_to(root).as_posix(),
    }


def test_selected_and_default_route_real_c111_status_change(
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
        selection = select_project(args, reviewed_native_model())
        with backend_client(
            selection, workbench_storage="memory", journal_storage="files"
        ) as client:
            client.start()
            assert client.health_state() == "ready"
            value = client._tool(
                "atom_lifecycle_change_atom_status",
                {"atom_id": "AN-S-2", "target_status": "archived"},
                None,
                None,
            )["value"]
            assert value["status"] == "completed"
            assert not source.exists()
            assert (
                selection.root / value["source"]["saved"]["path"]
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


def test_commit_refusal_preserves_reads_and_retries_on_fresh_basis(
    tmp_path, sealed, monkeypatch
):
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
        cross_project = KernelRead(
            other.database_socket,
            foreign.instance_id,
            grant=DatabaseGrant(
                "C111",
                foreign.instance_id,
                owner.lifecycle_catalog_grant.token,
            ),
        )
        with pytest.raises(KernelReadError) as denied:
            cross_project.lifecycle_catalog()
        assert denied.value.code == "database_grant_denied"
        with pytest.raises(KernelReadError) as denied:
            reader.select("SELECT 1")
        assert denied.value.code == "database_grant_denied"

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

        watched = _carrier(control, 6)
        deadline = monotonic() + 30
        while not (rows := _lookup(reader, generation, 6)):
            assert monotonic() < deadline, (
                "Rust watcher did not publish the Atom"
            )
            sleep(0.1)
        assert rows == [[generation, watched.relative_to(root).as_posix()]]


def test_partial_direct_effect_reaches_the_tool_receipt():
    owner = Mock(typed_publication=True)
    owner.publish_pending_atoms.side_effect = WorkbenchUnavailableError(
        "commit refused"
    )
    effects = [
        {"operation": "create", "target": "control/atom.md", "state": "known"}
    ]
    source_fault = {
        "code": "lifecycle_write_failed",
        "message": "Second effect failed",
    }
    value = complete_direct_lifecycle(owner, {"error": source_fault}, effects)[
        "result"
    ]["value"]
    assert value["status"] == "failed"
    assert value["effects"] == effects
    assert value["errors"][0] == source_fault
    assert value["errors"][1]["code"] == "projection_refresh_failed"
    assert value["publication"] == {
        "state": "failed",
        "message": "commit refused",
    }
    owner.publish_pending_atoms.assert_called_once_with(
        [
            {
                "operation": "create",
                "new_path": "control/atom.md",
                "old_path": None,
            }
        ],
        full=False,
    )
