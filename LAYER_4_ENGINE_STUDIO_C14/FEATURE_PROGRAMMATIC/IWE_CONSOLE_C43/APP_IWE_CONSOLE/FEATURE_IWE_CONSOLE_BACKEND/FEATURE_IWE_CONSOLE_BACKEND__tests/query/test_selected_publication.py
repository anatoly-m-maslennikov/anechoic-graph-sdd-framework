"""Qualify C45 publication against the sealed C115 process over its UDS."""

import asyncio
from contextlib import ExitStack, asynccontextmanager, suppress
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import socket
import sys
from time import monotonic, sleep
from unittest.mock import Mock
from uuid import uuid4

import httpx2
import pytest
from pydantic import BaseModel
from pydantic.dataclasses import dataclass

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_READER.atom_file_reader__pub import (
    AtomReference,
)
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import (
    KernelReadError,
    open_read,
)
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write import KernelWriteError
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    _instance_id,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
    kernel_client as kernel_module,
    selected_publication as publication_module,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client import (
    kernel_client,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.lifecycle_publication import (
    complete_direct_lifecycle,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.selected_publication import (
    pin_selected_schema_mode,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)


@dataclass(frozen=True)
class _Selection:
    parameters: dict


class _ProjectArgs(BaseModel):
    project_root: str
    control_root: str
    instance_id: str
    host_project_root: str | None
    manifest_sha256: str
    default_workbench_storage: str
    default_journal_storage: str


class _StartupBinding(BaseModel):
    selection: object
    model_pin: tuple[str, str, str]
    status_domains: object


class _WatcherSelection(BaseModel):
    root: Path
    control_relative: Path
    instance_id: str
    manifest_sha256: str


def test_selected_mode_pins_current_default_and_effective_workbench_key():
    default = _Selection({})
    assert pin_selected_schema_mode(default).parameters == {
        "runtime": {"iwe_console": {"schema_mode": 2}}
    }
    assert default.parameters == {}
    explicit = _Selection(
        {
            "runtime": {
                "workbench": {"schema_mode": 1},
                "iwe_console": {"storage": "memory"},
            }
        }
    )
    assert pin_selected_schema_mode(explicit).parameters["runtime"] == {
        "workbench": {"schema_mode": 1},
        "iwe_console": {"storage": "memory", "schema_mode": 2},
    }


@pytest.mark.parametrize("mode", [1, True, "2"])
def test_selected_refuses_ineligible_header_before_runtime(mode, monkeypatch):
    selection = _Selection(
        parameters={"runtime": {"workbench": {"schema_mode": mode}}}
    )
    start = Mock()
    monkeypatch.setenv("ANECHOIC_DATABASE_KERNEL", "C115")
    monkeypatch.setattr(kernel_module, "reviewed_native_model", Mock())
    monkeypatch.setattr(
        kernel_module, "select_project", Mock(return_value=selection)
    )
    monkeypatch.setattr(kernel_module, "run_manifest_runtime", start)
    with pytest.raises(
        ValueError, match="requires observed Header schema mode 2"
    ):
        with kernel_client(
            Mock(default_workbench_storage=None, default_journal_storage=None)
        ):
            pytest.fail("Ineligible kernel reached startup")
    start.assert_not_called()


@pytest.mark.parametrize(
    ("precommit_code", "postcommit_override", "should_confirm"),
    [
        ("workbench_unavailable", {}, True),
        ("forbidden", {}, False),
        ("workbench_unavailable", {"atom_epoch": 2}, False),
        ("workbench_unavailable", {"model_pin": ["foreign"]}, False),
        ("workbench_unavailable", {"capture": {}}, False),
        ("workbench_unavailable", {"catalog_generation": "foreign"}, False),
    ],
)
def test_startup_confirms_only_the_committed_c45_basis(
    precommit_code, postcommit_override, should_confirm, monkeypatch
):
    monkeypatch.setattr(
        publication_module, "capture_request", Mock(return_value={})
    )
    owner = object.__new__(publication_module.SelectedPublication)
    owner.binding = _StartupBinding(
        selection=object(),
        model_pin=("dir", "fingerprint", "descriptor"),
        status_domains=object(),
    )
    owner.instance = "instance"
    owner.selection = {}
    owner.catalog = {}
    owner.catalog_id = "catalog"
    owner._continuation = object()
    owner._startup_generation = "generation"
    owner._observations = Mock()
    owner._basis = Mock()
    owner._publish = Mock(
        return_value={"catalog_generation": "catalog", "atom_epoch": 1}
    )
    owner._basis.atom_basis.side_effect = [
        KernelReadError("precommit", code=precommit_code),
        {
            "catalog_generation": "catalog",
            "atom_epoch": 1,
            "model_pin": list(owner.binding.model_pin),
            "capture": None,
            **postcommit_override,
        },
    ]
    process = Mock(poll=lambda: None)
    if should_confirm:
        owner.start(object(), process)
        owner._observations.confirm_continuation.assert_called_once_with()
        assert owner.committed_launch_id == "generation"
    else:
        with pytest.raises((KernelReadError, WorkbenchUnavailableError)):
            owner.start(object(), process)
        owner._observations.confirm_continuation.assert_not_called()
        assert not hasattr(owner, "committed_launch_id")
    scope = {"events": [], "directories": [], "full": False, "archive": False}
    calls = owner._basis.atom_basis.call_args_list
    assert all(call.args == (scope,) and not call.kwargs for call in calls)
    assert len(calls) == (1 if precommit_code == "forbidden" else 2)
    if precommit_code == "forbidden":
        owner._publish.assert_not_called()


def test_selected_observation_coverage_and_watch_retry(tmp_path):
    launch_id = str(uuid4())
    batch = str(uuid4())
    owner = publication_module.selected_observation_owner(
        _WatcherSelection(
            root=tmp_path,
            instance_id="project",
            control_relative=Path("control"),
            manifest_sha256="1" * 64,
        ),
        "catalog",
        launch_id=launch_id,
    )
    startup = owner("project", "catalog", 0, "startup")
    assert startup["watcher"] == ("snapshot", [])
    assert "live_runs" not in startup
    event = {
        "operation": "move",
        "old_path": "control/source/a.md",
        "new_path": "control/target/a.md",
    }
    first = owner(
        "project",
        "catalog",
        1,
        "watcher_batch",
        batch=batch,
        events=[event],
        owner_epoch=launch_id,
        delivery_sequence=1,
    )
    again = owner(
        "project",
        "catalog",
        2,
        "watcher_batch",
        batch=batch,
        events=[event],
        owner_epoch=launch_id,
        delivery_sequence=1,
    )
    assert again["watcher"] == first["watcher"]
    mode, rows = first["watcher"]
    assert mode == "delta"
    assert [{key: row[key] for key in event} for row in rows] == [event]
    assert rows[0]["observed_at"]
    delivery = first["delivery_receipt"]
    owner.mark_sql_state(delivery, "committed")
    assert owner.ack(delivery, "completed") == {
        "receipt": delivery,
        "disposition": "completed",
    }
    retired = owner(
        "project",
        "catalog",
        2,
        "watcher_batch",
        batch=batch,
        events=[event],
        owner_epoch=launch_id,
        delivery_sequence=1,
    )
    assert (
        retired["delivery_state"] == "completed" and "watcher" not in retired
    )
    receipt = owner("project", "catalog", 2, "all")
    assert receipt["watcher"] == ("snapshot", rows)
    assert receipt["live_runs"] == receipt["runtime_diagnostics"] == ()
    facts = [
        json.loads(frame)
        for frame in publication_module._observation_frames(receipt)
    ]
    assert facts == [
        [
            "publication_facts",
            {
                "watcher": "snapshot",
                "live_runs": True,
                "runtime_diagnostics": True,
                "audit_roles": [],
            },
        ],
        ["change_log", rows[0]],
        ["publication_facts_end", None],
    ]
    with pytest.raises(WorkbenchUnavailableError, match="Foreign or stale"):
        owner("foreign", "catalog", 2, "all")
    (history,) = tmp_path.rglob("watcher-change-log.ndjson")
    history.write_text("malformed\n")
    with pytest.raises(
        WorkbenchUnavailableError, match="Watcher history unavailable"
    ):
        owner("project", "catalog", 2, "change_log")
    runtime = owner("project", "catalog", 2, "runtime_diagnostics")
    assert "live_runs" not in runtime
    assert runtime["runtime_diagnostics"] == ()


def test_watcher_commit_checks_same_upload_after_transport_failure():
    upload = Mock()
    receipt = {"accepted": True}
    upload.commit.side_effect = [KernelWriteError("transport"), receipt]
    assert publication_module._commit_watcher(upload) is receipt
    assert upload.commit.call_count == 2

    upload.reset_mock()
    upload.commit.side_effect = [
        KernelWriteError("transport"),
        KernelWriteError(
            "consumed", receipt={"code": "publication_state_conflict"}
        ),
    ]
    with pytest.raises(publication_module.WatcherCommitUnconfirmed):
        publication_module._commit_watcher(upload)
    assert upload.commit.call_count == 2


def test_unconfirmed_watcher_reconciles_without_another_delta(tmp_path):
    client = kernel_module.KernelClient(
        None,
        (Mock(), None),
        None,
        None,
        None,
        None,
        None,
        None,
        publication=Mock(),
    )
    client._admitted = Mock(
        root=tmp_path,
        control_relative=Path("control"),
        manifest_path=tmp_path / "control/manifest.md",
        structure_snapshot=None,
    )
    client._archive_complete = True
    client._publish_watched_atoms = Mock(
        side_effect=publication_module.WatcherCommitUnconfirmed("unknown")
    )
    client.publish_pending_atoms = Mock()
    client._rebuild_selected = Mock()
    batch_id = str(uuid4())
    receipt = Mock(batch_id=batch_id)
    client._publication.admit_watcher.return_value = Mock(
        receipt=receipt,
        delivery_state="active",
        sql_state="uncommitted",
    )
    client._publication.binding.realization_options = None
    batch = [_creation(tmp_path, tmp_path / "control/a.md")]
    with pytest.raises(publication_module.WatcherCommitUnconfirmed):
        client.source_events(
            batch, atom_source=True, watcher_batch_id=batch_id
        )
    client.source_events(batch, atom_source=True, watcher_batch_id=batch_id)
    client._publish_watched_atoms.assert_called_once_with(
        batch, watcher_receipt=receipt
    )
    client.publish_pending_atoms.assert_called_once_with(full=True)
    client._rebuild_selected.assert_called_once_with(
        "change_log", watcher_receipt=receipt
    )
    client._publication.admit_watcher.assert_called_once_with(
        batch_id, batch, 1
    )
    client._publication.acknowledge_watcher.assert_called_once_with(
        receipt, "completed"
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
        "2d380e2540f16dfb7f00ab3cd00c2bff1ac6c308ad68daa41a241a1646ae832a"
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
    return control, _ProjectArgs(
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
    return open_read(
        owner.database_socket,
        owner.selection.instance_id,
        credential=owner.lifecycle_catalog_grant,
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


def test_commit_refusal_preserves_reads_and_retries_on_fresh_basis(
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


@asynccontextmanager
async def _public_workbench(args):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    launcher = await asyncio.create_subprocess_exec(
        sys.executable,
        "-B",
        "-P",
        "-m",
        "FEATURE_PROGRAMMATIC.STUDIO_INGRESS_C117.shared_runtime",
        "--project-root",
        args.project_root,
        "--control-root",
        args.control_root,
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
    )
    try:
        async with httpx2.AsyncClient(
            base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=None
        ) as client:
            while launcher.returncode is None:
                try:
                    health = await client.get("/anechoic/health")
                except httpx2.ConnectError:
                    pass
                else:
                    if (
                        health.status_code == 200
                        and health.json().get("state") == "ready"
                    ):
                        break
                await asyncio.sleep(0.05)
            else:
                raise RuntimeError(
                    f"C117 exited during startup: {launcher.returncode}"
                )
            yield client
    finally:
        if launcher.returncode is None:
            with suppress(ProcessLookupError):
                launcher.terminate()
        await launcher.wait()


_SQL = "SELECT reference FROM atoms WHERE status_group = 'Current' ORDER BY reference"
_INLINE = {"result_delivery": "inline"}


async def _view_operations(call, interface, *, root, rows):
    workspace = await interface("workspace_open", session_id="session")
    assert workspace["project_root"] == root
    key = {"workspace_id": workspace["workspace_id"]}
    ids = {**key, "view_id": workspace["active_view_id"]}
    assert (await interface("workspace_list"))["items"] == [key]
    assert (await interface("workspace_get", **key))["active_view_id"] == ids[
        "view_id"
    ]
    update = await interface(
        "view_update", **ids, sql=_SQL, expected_revision=0
    )
    assert update["revision"] == 1
    assert (await interface("view_check", **ids))["valid"]
    run = await interface("view_run", **ids)
    view = await interface("view_fetch", **ids, **_INLINE)
    assert view["query_id"] == run["query_id"]
    assert view["rows"] == rows
    saved_run = await interface("view_run", **ids, save=True)
    saved_view = await call("view-save", ids)
    for op, arguments in (("view_create", key), ("view_duplicate", ids)):
        created = await interface(op, **arguments)
        other = {**key, "view_id": created["view_id"]}
        await interface("view_rename", **other, name="Renamed")
        assert (await interface("view_get", **other))["name"] == "Renamed"
        focus = await interface("view_focus", **other)
        assert focus["active_view_id"] == other["view_id"]
        await interface("view_remove", **other)
    assert len((await interface("view_list", **key))["views"]) == 1
    return saved_run, saved_view


async def _routed_rebuilds(call, atom_result):
    async def rebuild(target):
        receipt = await call("rebuild", {"target": target})
        assert receipt["target"] == target
        assert receipt["status"] == "ready"
        return receipt["result_ids"]

    old_id = atom_result["query_id"]
    for target in (
        f"workbench_results.query_{old_id}",
        "mrt.atoms",
        "workbench_results",
    ):
        new_id = (await rebuild(target))[old_id]
        assert new_id != old_id
        await call("page", {"query_id": old_id, **_INLINE}, 400)
        page = await call("page", {"query_id": new_id, **_INLINE})
        assert page["rows"] == atom_result["rows"]
        old_id = new_id
    observation_ids = await rebuild("ops.query_log_records")
    observation_remapped = old_id in observation_ids
    if observation_remapped:
        previous = old_id
        old_id = observation_ids[previous]
        assert old_id != previous
        await call("page", {"query_id": previous, **_INLINE}, 400)
    page = await call("page", {"query_id": old_id, **_INLINE})
    assert page["rows"] == atom_result["rows"]

    await rebuild("mrt.realization_edges")
    sql = (
        "SELECT s.relative_path, t.relative_path "
        "FROM import_edges e JOIN import_nodes s ON e.source_key = s.node_key "
        "JOIN import_nodes t ON e.target_key = t.node_key "
        "WHERE NOT e.derived ORDER BY ALL"
    )
    graph = await call("run", {"sql": sql, **_INLINE})
    expected = [["src/pkg/entry.py", "src/pkg/helper.py"]]
    assert graph["rows"] == expected
    new_ids = await rebuild("int.realization_import_sites")
    page = await call(
        "page", {"query_id": new_ids[graph["query_id"]], **_INLINE}
    )
    assert page["rows"] == expected
    atom = await call("run", {"sql": _SQL, **_INLINE})
    final = await rebuild("all")
    assert atom["query_id"] in final
    graph_id = new_ids[graph["query_id"]]
    assert graph_id in final
    for prior in (atom, page):
        rebuilt = await call(
            "page", {"query_id": final[prior["query_id"]], **_INLINE}
        )
        assert rebuilt["rows"] == prior["rows"]
    refusal = await call("rebuild", {"target": "unknown_table"}, 400)
    assert refusal["code"] == "value_error"
    assert "Unknown Workbench rebuild target" in refusal["error"]
    return graph["rows"], observation_remapped


async def _routed_native_audits(args, carrier, corrected):
    async with _public_workbench(args) as client:

        async def call(route, arguments):
            reply = await client.post(
                f"/anechoic/Example/api/{route}", json=arguments
            )
            assert reply.status_code == 200, (route, arguments, reply.text)
            return reply.json()

        async def run(sql):
            return await call("run", {"sql": sql, **_INLINE})

        summary = await run(
            'SELECT reference, "content.summary" FROM atoms '
            "WHERE reference IN ('AN-S-2', 'AN-S-4') ORDER BY reference"
        )
        assert summary["rows"] == [["AN-S-2", "Link"], ["AN-S-4", "Link"]]
        unsupported = await call(
            "check", {"sql": 'SELECT "content.claim" FROM atoms'}
        )
        assert unsupported["valid"] is False

        for alias in ("ops.live_runs", "ops.runtime_observations"):
            receipt = await call("rebuild", {"target": alias})
            assert receipt["status"] == "ready"
            assert (await run(f"SELECT * FROM {alias}"))["rows"] == []

        sql = (
            "SELECT reference, filename, observed FROM atom_schema_issues "
            "WHERE issue_category = 'undeclared_relation' ORDER BY reference"
        )
        retained = await run(sql)
        first = ["AN-S-2@1", carrier.name, "IS_REFERENCE"]
        other = ["AN-S-4@1", "AN-S-4-DES-SOLUTION--link.md", "IS_REFERENCE"]
        assert retained["rows"] == [first, other]
        carrier.write_text(corrected, encoding="utf-8")
        deadline = monotonic() + 20
        while True:
            page = await call(
                "page", {"query_id": retained["query_id"], **_INLINE}
            )
            if page["rows"] == [other]:
                break
            assert monotonic() < deadline, page
            await asyncio.sleep(0.1)

        receipt = await call("rebuild", {"target": "main.atom_schema_issues"})
        assert receipt["status"] == "ready"
        new_id = receipt["result_ids"][retained["query_id"]]
        assert new_id != retained["query_id"]
        assert (await call("page", {"query_id": new_id, **_INLINE}))[
            "rows"
        ] == [other]
        for target in (
            "atom_parse_issues",
            "atom_declared_carrier_issues",
            "atom_physical_carrier_issues",
            "mrt.issues_atoms",
        ):
            assert (await call("rebuild", {"target": target}))[
                "status"
            ] == "ready"
            assert (await run(f"SELECT * FROM {target}"))["rows"] == []


def test_public_c116_native_audits_and_summary(tmp_path, sealed, monkeypatch):
    monkeypatch.setenv("ANECHOIC_WORKBENCH_STORAGE", "memory")
    monkeypatch.setenv("ANECHOIC_JOURNAL_STORAGE", "files")
    for kernel in ("Current", "C115"):
        monkeypatch.setenv("ANECHOIC_DATABASE_KERNEL", kernel)
        control, args = _project(tmp_path / kernel, sealed)
        _configure_graph(control, args, False)
        first = _carrier(control, 2)
        corrected = first.read_text(encoding="utf-8")
        for carrier in (first, _carrier(control, 4)):
            text = carrier.read_text(encoding="utf-8")
            carrier.write_text(
                text.replace(
                    "REFERENCES: [AN-S-1]",
                    "REFERENCES: [AN-S-1], IS_REFERENCE: [AN-S-1]",
                ),
                encoding="utf-8",
            )
        asyncio.run(_routed_native_audits(args, first, corrected))


async def _routed_workbench(args, *, selected):
    async with _public_workbench(args) as client:

        async def call(route, arguments, status=200):
            reply = await client.post(
                f"/anechoic/Example/api/{route}", json=arguments
            )
            assert reply.status_code == status, (route, arguments, reply.text)
            return reply.json()

        async def interface(operation, **arguments):
            return await call(
                "interface", {"operation": operation, "arguments": arguments}
            )

        run = await call("run", {"sql": _SQL, **_INLINE})
        rows = run["rows"]
        assert rows == [["AN-S-1"], ["AN-S-2"]]
        page = await call("page", {"query_id": run["query_id"], **_INLINE})
        assert page == run
        check = await call("check", {"sql": _SQL})
        assert check["valid"]
        schema = await call("schema", {})
        reference = {"name": "reference", "type": "VARCHAR"}
        assert reference in schema["tables"]["atoms"]
        exported = await call("run", {"sql": _SQL, "result_delivery": "file"})
        report = Path(exported["result_file"]["path"])
        assert report.is_absolute() == selected
        assert (
            json.loads((Path(args.project_root) / report).read_bytes())["rows"]
            == rows
        )

        saved_run = await call(
            "run", {"sql": _SQL, **_INLINE, "save": True, "name": "Run"}
        )
        bookmark = await call("view-save", {"sql": _SQL, "name": "Bookmark"})
        view_run, view_save = await _view_operations(
            call,
            interface,
            root=args.project_root,
            rows=rows,
        )
        saved = (saved_run, bookmark, view_run, view_save)
        assert [value["kind"] for value in saved] == [
            "query",
            "view",
            "query",
            "view",
        ]
        assert len((await call("saved-list", {}))["items"]) == len(saved)
        for value in saved:
            loaded = await call("load", {"reference": value["saved_query_id"]})
            assert loaded["sql"] == _SQL
            assert loaded["kind"] == value["kind"]
        log = (await interface("query_log_list"))["items"][0]
        assert await interface("query_log_get", log_id=log["log_id"]) == log

        malformed = await call("run", {"sql": _SQL, "save": "false"}, 400)
        assert malformed["code"] == "tool_input_invalid"
        external = await call("page", {"query_id": "unknown", **_INLINE}, 400)
        assert external["code"] == "value_error"
        graph_rows = await _routed_rebuilds(call, run)

        effect = await client.post(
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
        assert effect.status_code == 200
        receipt = effect.json()["result"]["value"]
        assert receipt["status"] == "completed"
        if selected:
            assert receipt["publication"]["state"] == "published"
            assert (await call("run", {"sql": _SQL, **_INLINE}))["rows"] == [
                ["AN-S-1"]
            ]
        return (
            {key: value for key, value in run.items() if key != "query_id"},
            check,
            receipt["source"],
            graph_rows,
        )


def _configure_graph(control, args, config):
    path = next(control.glob("*PROJECT_MANIFEST*.md"))
    original = path.read_text(encoding="utf-8")
    parameters = {"runtime": {"workbench": {"import_graph": config}}}
    updated = original.replace(
        "prefix='AN'))", f"prefix='AN', parameters={parameters!r}))"
    )
    assert updated != original
    path.write_text(updated, encoding="utf-8")
    args.manifest_sha256 = sha256(path.read_bytes()).hexdigest()


def test_public_c116_workbench_selected_and_current(
    tmp_path, sealed, monkeypatch
):
    monkeypatch.setenv("ANECHOIC_WORKBENCH_STORAGE", "memory")
    monkeypatch.setenv("ANECHOIC_JOURNAL_STORAGE", "files")
    outcomes = []
    for kernel in ("Current", "C115"):
        selected = kernel == "C115"
        if selected:
            monkeypatch.setenv("ANECHOIC_DATABASE_KERNEL", kernel)
        else:
            monkeypatch.delenv("ANECHOIC_DATABASE_KERNEL", raising=False)
        control, args = _project(tmp_path / kernel, sealed)
        _carrier(control, 2)
        _configure_graph(control, args, {"python_roots": ["src"]})
        package = tmp_path / kernel / "src/pkg"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("")
        (package / "entry.py").write_text("import pkg.helper\n")
        (package / "helper.py").write_text("VALUE = 1\n")
        outcomes.append(
            asyncio.run(_routed_workbench(args, selected=selected))
        )
    assert outcomes[0][:-1] == outcomes[1][:-1]
    current_graph, current_remap = outcomes[0][-1]
    selected_graph, selected_remap = outcomes[1][-1]
    assert current_graph == selected_graph
    assert current_remap == selected_remap, (
        "ops.query_log_records remapping of the retained Atom Result",
        {"Current": current_remap, "C115": selected_remap},
    )


def test_public_c116_disabled_graph(tmp_path, sealed, monkeypatch):
    monkeypatch.setenv("ANECHOIC_WORKBENCH_STORAGE", "memory")
    monkeypatch.setenv("ANECHOIC_JOURNAL_STORAGE", "files")

    async def refusal(args):
        async with _public_workbench(args) as client:
            reply = await client.post(
                "/anechoic/Example/api/rebuild",
                json={"target": "realization_graph"},
            )
            assert reply.status_code == 400
            assert reply.json()["code"] == "value_error"
            assert reply.json()["error"] == "Realization Graph is disabled"

    for kernel in ("Current", "C115"):
        monkeypatch.setenv("ANECHOIC_DATABASE_KERNEL", kernel)
        control, args = _project(tmp_path / kernel, sealed)
        _configure_graph(control, args, False)
        asyncio.run(refusal(args))
