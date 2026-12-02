from pathlib import Path
from unittest.mock import Mock

import pytest
from pydantic import BaseModel
from FEATURE_PROGRAMMATIC.watcher_history.watcher_history import (
    WatcherChangeLog as RetainedHistory,
    _successor_binding as successor_binding,
    _verified_history_file as verified_history_file,
    selected_observation_owner,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
    WatcherChangeLog,
)

EPOCH = "00000000-0000-4000-8000-0000000000aa"
BATCH = "00000000-0000-4000-8000-000000000001"


class _WatcherSelection(BaseModel):
    root: Path
    control_relative: str | Path
    instance_id: str
    manifest_sha256: str
    control_root: Path | None = None


class _ManifestIdentity(BaseModel):
    manifest_sha256: str


class _AtomCapture(BaseModel):
    deferred_archives: list[str] | None = None


class _AtomSubmission(BaseModel):
    epoch: int
    selection: _WatcherSelection
    watcher_receipt: dict
    archive: bool
    instance_id: str
    model_pin: tuple[str, str, str]
    operation: str
    paths: list[str]


class _AtomProofScope(BaseModel):
    watcher_commit: object
    events: list
    directories: set
    full: bool
    archive: bool
    selection: object


def test_admission_keeps_equal_observations_and_reuses_only_batch_id(tmp_path):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    owner = history.batch_owner(selection, owner_epoch=EPOCH)
    event = {
        "operation": "create",
        "old_path": None,
        "new_path": "control/a.md",
    }
    request = {
        "instance_id": "project",
        "manifest_sha256": "manifest",
        "owner_epoch": EPOCH,
        "delivery_sequence": 1,
        "batch_id": "00000000-0000-4000-8000-000000000001",
        "events": [event, event],
    }
    first = owner.admit(request)
    assert owner.admit(request) is first
    assert len(history._read()) == 2
    with pytest.raises(ValueError, match="identity changed"):
        owner.admit(request | {"events": [event]})
    first["sql_state"] = "committed"
    owner.acknowledge(first["receipt"], "completed")
    owner.admit(
        request
        | {
            "batch_id": "00000000-0000-4000-8000-000000000002",
            "delivery_sequence": 2,
        }
    )
    assert len(history._read()) == 4


def test_admission_projects_boundary_without_inventing_events(tmp_path):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    owner = history.batch_owner(selection, owner_epoch=EPOCH)
    request = {
        "instance_id": "project",
        "manifest_sha256": "manifest",
        "owner_epoch": EPOCH,
        "delivery_sequence": 1,
        "batch_id": "00000000-0000-4000-8000-000000000001",
        "events": [
            {
                "operation": "move",
                "old_path": "outside/a",
                "new_path": "control/a",
            },
            {
                "operation": "move",
                "old_path": "control/b",
                "new_path": "outside/b",
            },
            {"operation": "update", "old_path": None, "new_path": "outside/c"},
        ],
    }
    entry = owner.admit(request)
    assert [
        (r["operation"], r["old_path"], r["new_path"]) for r in entry["rows"]
    ] == [
        ("create", None, "control/a"),
        ("remove", "control/b", None),
    ]
    with pytest.raises(ValueError, match="identity changed"):
        owner.admit(request | {"manifest_sha256": "foreign"})


def test_uncertain_append_refuses_refresh_or_replay(tmp_path, monkeypatch):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    owner = history.batch_owner(selection, owner_epoch=EPOCH)
    request = {
        "instance_id": "project",
        "manifest_sha256": "manifest",
        "owner_epoch": EPOCH,
        "delivery_sequence": 1,
        "batch_id": "00000000-0000-4000-8000-000000000001",
        "events": [
            {"operation": "create", "old_path": None, "new_path": "control/a"}
        ],
    }

    def ambiguous_write(_rows):
        raise OSError("ambiguous write")

    monkeypatch.setattr(history, "_append", ambiguous_write)
    with pytest.raises(Exception, match="admission is uncertain"):
        owner.admit(request)
    with pytest.raises(Exception, match="admission is uncertain"):
        owner.admit(request)


def test_rebind_has_freshness_witness_and_does_not_append(tmp_path):
    base = {
        "root": tmp_path,
        "control_root": tmp_path / "control",
        "control_relative": "control",
        "instance_id": "project",
    }
    old = _WatcherSelection(**base, manifest_sha256="old")
    new = _WatcherSelection(**base, manifest_sha256="new")
    history = WatcherChangeLog(tmp_path)
    owner = history.batch_owner(old, owner_epoch=EPOCH)
    request = {
        "instance_id": "project",
        "manifest_sha256": "old",
        "owner_epoch": EPOCH,
        "delivery_sequence": 1,
        "batch_id": "00000000-0000-4000-8000-000000000001",
        "events": [
            {"operation": "create", "old_path": None, "new_path": "control/a"}
        ],
    }
    admitted = owner.admit(request)
    before = history._read()
    rebound = owner.rebind(admitted["receipt"], new)
    assert "atom_commit" not in rebound
    assert history._read() == before
    assert rebound["replace"] and rebound["rows"] == before
    assert rebound["history_revision"] == owner.revision(before)
    assert rebound["sql_state"] == "uncommitted"
    rebound["sql_state"] = "unknown"
    assert owner.rebind(admitted["receipt"], new) is rebound
    assert owner.rebind(rebound["receipt"], new) is rebound
    assert rebound["sql_state"] == "unknown"
    with pytest.raises(ValueError, match="stale"):
        owner.lookup(admitted["receipt"])
    rebound["sql_state"] = "committed"
    owner.acknowledge(rebound["receipt"], "completed")
    owner.admit(
        request
        | {
            "delivery_sequence": 2,
            "manifest_sha256": "new",
            "batch_id": "00000000-0000-4000-8000-000000000002",
        }
    )
    assert rebound["history_revision"] != owner.revision(history._read())


@pytest.mark.parametrize("state", ["unknown", "committed", "marker"])
def test_current_rebind_fences_prior_outcome_and_keeps_same_binding(
    tmp_path, state
):
    base = {
        "root": tmp_path,
        "control_root": tmp_path / "control",
        "control_relative": "control",
        "instance_id": "project",
    }
    old = _WatcherSelection(**base, manifest_sha256="old")
    new = _WatcherSelection(**base, manifest_sha256="new")
    history = WatcherChangeLog(tmp_path)
    owner = history.batch_owner(old, owner_epoch=EPOCH)
    entry = owner.admit(
        {
            "instance_id": "project",
            "manifest_sha256": "old",
            "owner_epoch": EPOCH,
            "delivery_sequence": 1,
            "batch_id": BATCH,
            "events": [
                {
                    "operation": "create",
                    "old_path": None,
                    "new_path": "control/a",
                }
            ],
        }
    )
    before = history._path.read_bytes()
    entry["sql_state"] = "uncommitted" if state == "marker" else state
    if state == "marker":
        entry["atom_commit"] = {"sentinel": "old binding"}
    assert owner.rebind(entry["receipt"], old) is entry
    with pytest.raises(Exception, match="resolved before Manifest rebind"):
        owner.rebind(entry["receipt"], new)
    assert owner.active is entry and history._path.read_bytes() == before


@pytest.fixture
def successor(tmp_path, monkeypatch):
    root = tmp_path.stat()
    binding = {
        "selection_sha256": "selection",
        "manifest_sha256": "manifest",
        "model_fingerprint": "model",
        "model_descriptor_sha256": "descriptor",
        "structure_sha256": "structure",
        "catalog_generation": "new",
        "root_device": root.st_dev,
        "root_inode": root.st_ino,
    }
    monkeypatch.setattr(
        "FEATURE_PROGRAMMATIC.watcher_history.watcher_history._successor_binding",
        lambda *_args: binding,
    )
    return binding


def test_selected_continuation_retains_rows_and_failed_startup_is_retryable(
    tmp_path, successor
):
    successor["catalog_generation"] = "new-catalog"
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    old = selected_observation_owner(selection, "old-catalog", launch_id=EPOCH)
    event = {"operation": "create", "old_path": None, "new_path": "control/a"}
    admitted = old(
        "project",
        "old-catalog",
        1,
        "watcher_batch",
        batch=BATCH,
        owner_epoch=EPOCH,
        delivery_sequence=1,
        events=[event, event],
    )
    old.mark_sql_state(admitted["delivery_receipt"], "committed")
    old.ack(admitted["delivery_receipt"], "completed")
    witness = old.seal_continuation("handoff", successor)
    continuation = {
        "handoff_id": "handoff",
        "predecessor_catalog": "old-catalog",
        "predecessor_launch_id": EPOCH,
        "successor": successor,
        "witness": witness,
    }
    first = selected_observation_owner(
        selection,
        "new-catalog",
        launch_id="00000000-0000-4000-8000-0000000000ac",
        model_pin=("p", "m", "d"),
        continuity_authority=old.continuity_handle,
        continuation=continuation,
    )
    rows = first("project", "new-catalog", 0, "startup")["watcher"][1]
    assert rows == admitted["watcher"][1]
    retry = selected_observation_owner(
        selection,
        "new-catalog",
        launch_id="00000000-0000-4000-8000-0000000000ac",
        model_pin=("p", "m", "d"),
        continuity_authority=old.continuity_handle,
        continuation=continuation,
    )
    assert retry("project", "new-catalog", 0, "startup")["watcher"][1] == rows
    retry.confirm_continuation()
    with pytest.raises(Exception, match="history unavailable"):
        first("project", "new-catalog", 0, "startup")
    with pytest.raises(Exception, match="history unavailable"):
        selected_observation_owner(
            selection,
            "new-catalog",
            launch_id="00000000-0000-4000-8000-0000000000ad",
            model_pin=("p", "m", "d"),
            continuity_authority=old.continuity_handle,
            continuation=continuation,
        )


def test_selected_continuation_detects_deleted_history(tmp_path, successor):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    old = selected_observation_owner(selection, "old", launch_id=EPOCH)
    event = {"operation": "create", "old_path": None, "new_path": "control/a"}
    admitted = old(
        "project",
        "old",
        1,
        "watcher_batch",
        batch=BATCH,
        owner_epoch=EPOCH,
        delivery_sequence=1,
        events=[event],
    )
    old.mark_sql_state(admitted["delivery_receipt"], "committed")
    old.ack(admitted["delivery_receipt"], "completed")
    history = WatcherChangeLog(tmp_path)
    before = history._path.read_bytes()
    history._path.unlink()
    with pytest.raises(Exception, match="history unavailable"):
        old.seal_continuation("handoff", successor)
    assert old.continuity_status() == {"state": "fenced"}
    history._path.write_bytes(before)
    with pytest.raises(Exception, match="cannot be sealed"):
        old.seal_continuation("handoff", successor)
    old2 = selected_observation_owner(
        selection, "old", launch_id="00000000-0000-4000-8000-0000000000ab"
    )
    witness = old2.seal_continuation("handoff", successor)
    history._path.unlink()
    continuation = {
        "handoff_id": "handoff",
        "predecessor_catalog": "old",
        "predecessor_launch_id": "00000000-0000-4000-8000-0000000000ab",
        "successor": successor,
        "witness": witness,
    }
    with pytest.raises(Exception, match="history unavailable"):
        selected_observation_owner(
            selection,
            "new",
            launch_id="00000000-0000-4000-8000-0000000000ac",
            model_pin=("p", "m", "d"),
            continuity_authority=old2.continuity_handle,
            continuation=continuation,
        )
    assert old2.continuity_status() == {"state": "fenced"}
    history._path.write_bytes(before)
    with pytest.raises(Exception, match="history unavailable"):
        selected_observation_owner(
            selection,
            "new",
            launch_id="00000000-0000-4000-8000-0000000000ad",
            model_pin=("p", "m", "d"),
            continuity_authority=old2.continuity_handle,
            continuation=continuation,
        )


@pytest.mark.parametrize("present", [False, True])
def test_selected_continuation_distinguishes_absent_from_present_empty(
    tmp_path, present, successor
):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    if present:
        history._write([])
    old = selected_observation_owner(selection, "old", launch_id=EPOCH)
    witness = old.seal_continuation("handoff", successor)
    assert witness["payload"]["state"]["present"] is present
    continuation = {
        "handoff_id": "handoff",
        "predecessor_catalog": "old",
        "predecessor_launch_id": EPOCH,
        "successor": successor,
        "witness": witness,
    }
    successor = selected_observation_owner(
        selection,
        "new",
        launch_id="00000000-0000-4000-8000-0000000000ac",
        model_pin=("p", "m", "d"),
        continuity_authority=old.continuity_handle,
        continuation=continuation,
    )
    assert successor("project", "new", 0, "startup")["watcher"] == (
        "snapshot",
        [],
    )
    assert history._path.exists() is present
    successor.confirm_continuation()
    with pytest.raises(Exception, match="history unavailable"):
        selected_observation_owner(
            selection,
            "new",
            launch_id="another",
            model_pin=("p", "m", "d"),
            continuity_authority=old.continuity_handle,
            continuation=continuation,
        )


def test_selected_continuation_rejects_foreign_binding(tmp_path, successor):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    old = selected_observation_owner(selection, "old", launch_id=EPOCH)
    witness = old.seal_continuation("handoff", successor)
    continuation = {
        "handoff_id": "wrong",
        "predecessor_catalog": "old",
        "predecessor_launch_id": EPOCH,
        "successor": successor,
        "witness": witness,
    }
    with pytest.raises(Exception, match="history unavailable"):
        selected_observation_owner(
            selection,
            "new",
            launch_id="00000000-0000-4000-8000-0000000000ac",
            model_pin=("p", "m", "d"),
            continuity_authority=old.continuity_handle,
            continuation=continuation,
        )
    wrong = dict(successor, manifest_sha256="other")
    continuation["handoff_id"] = "handoff"
    continuation["successor"] = wrong
    with pytest.raises(Exception, match="history unavailable"):
        selected_observation_owner(
            selection,
            "new",
            launch_id="00000000-0000-4000-8000-0000000000ac",
            model_pin=("p", "m", "d"),
            continuity_authority=old.continuity_handle,
            continuation=continuation,
        )


def test_selected_owner_fences_external_change_during_append(
    tmp_path, monkeypatch, successor
):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    old = selected_observation_owner(selection, "old", launch_id=EPOCH)
    append = RetainedHistory._append

    def changed_then_append(history, rows):
        history._path.parent.mkdir(parents=True, exist_ok=True)
        history._path.write_bytes(b"\n")
        append(history, rows)

    monkeypatch.setattr(RetainedHistory, "_append", changed_then_append)
    event = {"operation": "create", "old_path": None, "new_path": "control/a"}
    with pytest.raises(Exception, match="history unavailable"):
        old(
            "project",
            "old",
            1,
            "watcher_batch",
            batch=BATCH,
            owner_epoch=EPOCH,
            delivery_sequence=1,
            events=[event],
        )
    with pytest.raises(Exception, match="cannot be sealed"):
        old.seal_continuation("handoff", successor)


def test_selected_continuation_defers_retention_until_startup_commit(
    tmp_path, successor
):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    history._write(
        [
            {
                "observed_at": "2000-01-01T00:00:00+00:00",
                "operation": "create",
                "old_path": None,
                "new_path": "control/old",
            }
        ]
    )
    old = selected_observation_owner(selection, "old", launch_id=EPOCH)
    witness = old.seal_continuation("handoff", successor)
    original = history._path.read_bytes()
    continuation = {
        "handoff_id": "handoff",
        "predecessor_catalog": "old",
        "predecessor_launch_id": EPOCH,
        "successor": successor,
        "witness": witness,
    }
    successor = selected_observation_owner(
        selection,
        "new",
        launch_id="00000000-0000-4000-8000-0000000000ac",
        model_pin=("p", "m", "d"),
        continuity_authority=old.continuity_handle,
        continuation=continuation,
    )
    assert successor("project", "new", 0, "startup")["watcher"] == (
        "snapshot",
        [],
    )
    assert history._path.read_bytes() == original
    successor.confirm_continuation()
    assert history._path.read_bytes() == b""


def test_independent_observation_does_not_read_watcher_history(tmp_path):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    history._write([])
    owner = selected_observation_owner(selection, "catalog", launch_id=EPOCH)
    history._path.unlink()
    assert owner("project", "catalog", 1, "live_runs")["live_runs"] == ()
    with pytest.raises(Exception, match="history unavailable"):
        owner("project", "catalog", 1, "change_log")
    assert (
        owner("project", "catalog", 1, "runtime_diagnostics")[
            "runtime_diagnostics"
        ]
        == ()
    )


def test_selected_owner_latches_failed_postwrite_read(tmp_path, monkeypatch):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    owner = selected_observation_owner(selection, "catalog", launch_id=EPOCH)
    verified = verified_history_file
    calls = 0

    def fail_second_read(history, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("post-write read failed")
        return verified(history, **kwargs)

    monkeypatch.setattr(
        "FEATURE_PROGRAMMATIC.watcher_history.watcher_history._verified_history_file",
        fail_second_read,
    )
    event = {"operation": "create", "old_path": None, "new_path": "control/a"}
    with pytest.raises(Exception, match="history unavailable"):
        owner(
            "project",
            "catalog",
            1,
            "watcher_batch",
            batch=BATCH,
            owner_epoch=EPOCH,
            delivery_sequence=1,
            events=[event],
        )
    WatcherChangeLog(tmp_path)._path.unlink()
    with pytest.raises(Exception, match="cannot be sealed"):
        owner.seal_continuation("handoff", "next")
    assert owner("project", "catalog", 1, "live_runs")["live_runs"] == ()


def test_continuation_binds_real_successor_selection_and_model(tmp_path):
    from hashlib import sha256
    from pathlib import Path

    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
        NativeProjectSelection,
    )

    control = tmp_path / "control"
    control.mkdir()
    manifest = control / "manifest.md"
    manifest.write_bytes(b"manifest")
    structure = tmp_path / "structure.json"
    structure.write_bytes(b"structure")
    selection = NativeProjectSelection(
        root=tmp_path,
        control_root=control,
        control_relative=Path("control"),
        instance_id="project",
        project_name="Example",
        project_prefix="AN",
        manifest_path=manifest,
        manifest_ref="AN-S-1@1",
        manifest_sha256=sha256(b"manifest").hexdigest(),
        structure_snapshot=structure,
    )
    model_pin = ("generation", "model", "descriptor")
    binding = successor_binding(selection, "new", model_pin)
    old = selected_observation_owner(selection, "old", launch_id=EPOCH)
    witness = old.seal_continuation("handoff", binding)
    continuation = {
        "handoff_id": "handoff",
        "predecessor_catalog": "old",
        "predecessor_launch_id": EPOCH,
        "successor": binding,
        "witness": witness,
    }
    with pytest.raises(Exception, match="history unavailable"):
        selected_observation_owner(
            selection,
            "new",
            launch_id="00000000-0000-4000-8000-0000000000ac",
            model_pin=("generation", "wrong-model", "descriptor"),
            continuity_authority=old.continuity_handle,
            continuation=continuation,
        )
    next_owner = selected_observation_owner(
        selection,
        "new",
        launch_id="00000000-0000-4000-8000-0000000000ac",
        model_pin=model_pin,
        continuity_authority=old.continuity_handle,
        continuation=continuation,
    )
    assert next_owner("project", "new", 0, "startup")["watcher"] == (
        "snapshot",
        [],
    )


def test_current_owner_fences_deleted_formerly_present_history(tmp_path):
    selection = _WatcherSelection(
        root=tmp_path,
        control_root=tmp_path / "control",
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    owner = history.batch_owner(selection, owner_epoch=EPOCH)
    request = {
        "instance_id": "project",
        "manifest_sha256": "manifest",
        "owner_epoch": EPOCH,
        "delivery_sequence": 1,
        "batch_id": "00000000-0000-4000-8000-000000000001",
        "events": [
            {"operation": "create", "old_path": None, "new_path": "control/a"}
        ],
    }
    admitted = owner.admit(request)
    original = history._path.read_bytes()
    history._path.unlink()
    replacement = _WatcherSelection(
        root=tmp_path,
        control_root=tmp_path / "control",
        control_relative="control",
        instance_id="project",
        manifest_sha256="new-manifest",
    )
    with pytest.raises(Exception, match="history unavailable"):
        owner.rebind(admitted["receipt"], replacement)
    history._path.write_bytes(original)
    with pytest.raises(Exception, match="uncertain"):
        owner.verified_rows()


def test_current_owner_distinguishes_known_empty_from_disappearance(tmp_path):
    selection = _WatcherSelection(
        root=tmp_path,
        control_root=tmp_path / "control",
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    history._write([])
    owner = history.batch_owner(selection, owner_epoch=EPOCH)
    assert owner.verified_rows() == []
    history._path.unlink()
    with pytest.raises(Exception, match="history unavailable"):
        owner.verified_rows()


@pytest.mark.parametrize("carrier", ["root", "control", "outside"])
def test_current_rebind_accepts_only_governed_manifest_placements(
    tmp_path, carrier
):
    import threading
    from hashlib import sha256
    from pathlib import Path

    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
        NativeProjectSelection,
    )
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_query_runtime import (
        NativeQueryRuntime,
    )

    control = tmp_path / "control"
    control.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    manifest = {"root": tmp_path, "control": control, "outside": outside}[
        carrier
    ] / "manifest.md"
    manifest.write_bytes(b"manifest")
    selection = NativeProjectSelection(
        root=tmp_path,
        control_root=control,
        control_relative=Path("control"),
        instance_id="project",
        project_name="Example",
        project_prefix="AN",
        manifest_path=manifest,
        manifest_ref="AN-S-1@1",
        manifest_sha256=sha256(b"manifest").hexdigest(),
    )
    owner = NativeQueryRuntime.__new__(NativeQueryRuntime)
    owner.selection = selection
    owner._interface_lock = threading.RLock()
    owner._inputs = Mock(
        model_generation=("generation", "model", "descriptor")
    )
    owner._change_log = WatcherChangeLog(tmp_path)
    owner._watcher_batches = owner._change_log.batch_owner(
        selection, owner_epoch=EPOCH
    )
    owner._owner = lambda: object()
    admitted = owner._watcher_batches.admit(
        {
            "instance_id": "project",
            "manifest_sha256": selection.manifest_sha256,
            "owner_epoch": EPOCH,
            "delivery_sequence": 1,
            "batch_id": "00000000-0000-4000-8000-000000000001",
            "events": [
                {
                    "operation": "create",
                    "old_path": None,
                    "new_path": "control/a",
                }
            ],
        }
    )
    request = {
        "receipt": admitted["receipt"],
        "selection": selection,
        "model_pin": ["generation", "model", "descriptor"],
    }
    if carrier == "outside":
        with pytest.raises(Exception, match="attestation"):
            owner.watcher_batch_admit(request)
    else:
        result = owner.watcher_batch_admit(request)
        assert (
            result["receipt"]["manifest_sha256"] == selection.manifest_sha256
        )
        assert result["sql_state"] == "uncommitted"


def test_current_delivery_lifecycle_binds_epoch_and_bounded_receipts(tmp_path):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    owner = history.batch_owner(selection, owner_epoch=EPOCH)
    event = {"operation": "create", "old_path": None, "new_path": "control/a"}
    request = {
        "instance_id": "project",
        "manifest_sha256": "manifest",
        "owner_epoch": EPOCH,
        "delivery_sequence": 1,
        "batch_id": BATCH,
        "events": [event, event],
    }
    entry = owner.admit(request)
    with pytest.raises(ValueError, match="identity changed"):
        owner.admit(request | {"delivery_sequence": 2})
    with pytest.raises(ValueError, match="not confirmed"):
        owner.acknowledge(entry["receipt"], "completed")
    entry["sql_state"] = "unknown"
    with pytest.raises(ValueError, match="not confirmed"):
        owner.acknowledge(entry["receipt"], "completed")
    entry["sql_state"] = "committed"
    echo = owner.acknowledge(entry["receipt"], "completed")
    assert owner.acknowledge(entry["receipt"], "completed") == echo
    replay = owner.admit(request)
    assert replay["delivery_state"] == "completed" and "rows" not in replay
    with pytest.raises(ValueError, match="identity changed"):
        owner.admit(request | {"events": [event]})
    with pytest.raises(ValueError, match="Foreign"):
        owner.admit(
            request | {"owner_epoch": "00000000-0000-4000-8000-0000000000ab"}
        )
    second = owner.admit(
        request
        | {
            "delivery_sequence": 2,
            "batch_id": "00000000-0000-4000-8000-000000000002",
        }
    )
    second["sql_state"] = "committed"
    owner.acknowledge(second["receipt"], "completed")
    with pytest.raises(ValueError, match="stale"):
        owner.admit(request)
    assert len(history._read()) == 4
    assert set(owner.tombstone) == {
        "receipt",
        "original_receipt",
        "sql_state",
        "delivery_state",
    }


def test_selected_delivery_ack_retains_no_rows_and_never_regresses(tmp_path):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    owner = selected_observation_owner(selection, "catalog", launch_id=EPOCH)
    event = {"operation": "create", "old_path": None, "new_path": "control/a"}

    def deliver(sequence, batch=BATCH, events=None):
        return owner(
            "project",
            "catalog",
            1,
            "watcher_batch",
            batch=batch,
            owner_epoch=EPOCH,
            delivery_sequence=sequence,
            events=[event, event] if events is None else events,
        )

    with pytest.raises(Exception, match="history unavailable"):
        owner(
            "project",
            "catalog",
            1,
            "watcher_batch",
            batch=BATCH,
            owner_epoch="00000000-0000-4000-8000-0000000000ab",
            delivery_sequence=1,
            events=[event],
        )
    with pytest.raises(Exception, match="history unavailable"):
        deliver(2)
    first = deliver(1)
    receipt = first["delivery_receipt"]
    owner.mark_sql_state(receipt, "unknown")
    assert "watcher" not in deliver(1)
    with pytest.raises(ValueError, match="not confirmed"):
        owner.ack(receipt, "completed")
    owner.mark_sql_state(receipt, "committed")
    with pytest.raises(ValueError, match="regress"):
        owner.mark_sql_state(receipt, "unknown")
    echo = owner.ack(receipt, "completed")
    assert owner.ack(receipt, "completed") == echo
    replay = deliver(1)
    assert replay["delivery_state"] == "completed" and "watcher" not in replay
    with pytest.raises(Exception, match="history unavailable"):
        deliver(1, events=[event])
    second = deliver(2, "00000000-0000-4000-8000-000000000002")
    owner.mark_sql_state(second["delivery_receipt"], "committed")
    owner.ack(second["delivery_receipt"], "completed")
    with pytest.raises(Exception, match="history unavailable"):
        deliver(1)
    assert len(WatcherChangeLog(tmp_path)._read()) == 4


def test_current_unknown_reconciliation_refuses_missing_history(tmp_path):
    from unittest.mock import Mock

    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_query_runtime import (
        NativeQueryRuntime,
    )

    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    batches = history.batch_owner(selection, owner_epoch=EPOCH)
    entry = batches.admit(
        {
            "instance_id": "project",
            "manifest_sha256": "manifest",
            "owner_epoch": EPOCH,
            "delivery_sequence": 1,
            "batch_id": BATCH,
            "events": [
                {
                    "operation": "create",
                    "old_path": None,
                    "new_path": "control/a",
                }
            ],
        }
    )
    entry["sql_state"] = "unknown"
    history._path.unlink()
    store = Mock(_connection=Mock())
    owner = Mock(_watcher_batches=batches, _change_log=history)
    with pytest.raises(Exception, match="history unavailable"):
        NativeQueryRuntime._stage_watcher_entry(owner, store, entry)
    store._connection.execute.assert_not_called()


@pytest.mark.parametrize("selected", [False, True])
def test_terminal_fence_holds_epoch_and_reports_recorded_sql_state(
    tmp_path, selected
):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    event = {"operation": "create", "old_path": None, "new_path": "control/a"}
    if selected:
        owner = selected_observation_owner(
            selection, "catalog", launch_id=EPOCH
        )

        def deliver(sequence, batch=BATCH):
            return owner(
                "project",
                "catalog",
                1,
                "watcher_batch",
                batch=batch,
                owner_epoch=EPOCH,
                delivery_sequence=sequence,
                events=[event],
            )

        first = deliver(1)
        receipt = first["delivery_receipt"]
        owner.mark_sql_state(receipt, "unknown")
        owner.ack(receipt, "fenced")
        replay = deliver(1)
        assert (
            replay["delivery_state"] == "fenced"
            and replay["sql_state"] == "unknown"
        )
        assert "watcher" not in replay
        with pytest.raises(Exception, match="history unavailable"):
            deliver(2, "00000000-0000-4000-8000-000000000002")
    else:
        history = WatcherChangeLog(tmp_path)
        owner = history.batch_owner(selection, owner_epoch=EPOCH)
        request = {
            "instance_id": "project",
            "manifest_sha256": "manifest",
            "owner_epoch": EPOCH,
            "delivery_sequence": 1,
            "batch_id": BATCH,
            "events": [event],
        }
        first = owner.admit(request)
        first["sql_state"] = "unknown"
        owner.acknowledge(first["receipt"], "fenced")
        replay = owner.admit(request)
        assert (
            replay["delivery_state"] == "fenced"
            and replay["sql_state"] == "unknown"
        )
        assert "rows" not in replay
        with pytest.raises(ValueError, match="stale"):
            owner.admit(
                request
                | {
                    "delivery_sequence": 2,
                    "batch_id": "00000000-0000-4000-8000-000000000002",
                }
            )


def test_current_watcher_requires_epoch_bound_at_owner_start(tmp_path):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    owner = WatcherChangeLog(tmp_path).batch_owner(selection)
    request = {
        "instance_id": "project",
        "manifest_sha256": "manifest",
        "owner_epoch": EPOCH,
        "delivery_sequence": 1,
        "batch_id": BATCH,
        "events": [
            {"operation": "create", "old_path": None, "new_path": "control/a"}
        ],
    }
    with pytest.raises(ValueError, match="Foreign"):
        owner.admit(request)
    with pytest.raises(ValueError, match="Invalid watcher owner epoch"):
        WatcherChangeLog(tmp_path).batch_owner(
            selection, owner_epoch="00000000-0000-0000-0000-000000000000"
        )


def test_continuity_rotation_is_independent_per_project(tmp_path, monkeypatch):
    def make_binding(selection, catalog, _model_pin):
        root = selection.root.stat()
        return {
            "selection_sha256": selection.instance_id,
            "manifest_sha256": "manifest",
            "model_fingerprint": "model",
            "model_descriptor_sha256": "descriptor",
            "structure_sha256": "structure",
            "catalog_generation": catalog,
            "root_device": root.st_dev,
            "root_inode": root.st_ino,
        }

    monkeypatch.setattr(
        "FEATURE_PROGRAMMATIC.watcher_history.watcher_history._successor_binding",
        make_binding,
    )
    prepared = []
    for name in ("one", "two"):
        root = tmp_path / name
        root.mkdir()
        selection = _WatcherSelection(
            root=root,
            control_relative="control",
            instance_id=name,
            manifest_sha256="manifest",
        )
        old = selected_observation_owner(selection, "old", launch_id=EPOCH)
        successor = make_binding(selection, "new", None)
        witness = old.seal_continuation("handoff", successor)
        continuation = {
            "handoff_id": "handoff",
            "predecessor_catalog": "old",
            "predecessor_launch_id": EPOCH,
            "successor": successor,
            "witness": witness,
        }
        child = selected_observation_owner(
            selection,
            "new",
            launch_id="00000000-0000-4000-8000-0000000000ac",
            model_pin=("p", "m", "d"),
            continuation=continuation,
            continuity_authority=old.continuity_handle,
        )
        prepared.append((selection, old, child, continuation))
    first_selection, first_old, first_child, first_handoff = prepared[0]
    second_selection, _, second_child, _ = prepared[1]
    assert first_child(first_selection.instance_id, "new", 0, "startup")[
        "watcher"
    ] == ("snapshot", [])
    first_child.confirm_continuation()
    assert second_child(second_selection.instance_id, "new", 0, "startup")[
        "watcher"
    ] == ("snapshot", [])
    second_child.confirm_continuation()
    first_old.close_continuity()
    first_old.close_continuity()
    with pytest.raises(Exception, match="history unavailable"):
        selected_observation_owner(
            first_selection,
            "new",
            launch_id="00000000-0000-4000-8000-0000000000ad",
            model_pin=("p", "m", "d"),
            continuation=first_handoff,
            continuity_authority=first_old.continuity_handle,
        )


def test_current_atom_proof_requires_completed_exact_active_attempt(
    tmp_path, monkeypatch
):
    import threading

    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime import (
        native_query_projection as projection,
    )

    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    batches = WatcherChangeLog(tmp_path).batch_owner(
        selection, owner_epoch=EPOCH
    )
    entry = batches.admit(
        {
            "instance_id": "project",
            "manifest_sha256": "manifest",
            "owner_epoch": EPOCH,
            "delivery_sequence": 1,
            "batch_id": BATCH,
            "events": [
                {
                    "operation": "create",
                    "old_path": None,
                    "new_path": "control/a",
                }
            ],
        }
    )
    receipt = entry["receipt"]
    owner = projection.NativeQueryProjection()
    owner.selection = selection
    owner._projection_selection = selection
    owner._inputs = Mock(
        model_generation=("generation", "model", "descriptor"),
        status_domains=None,
    )
    owner._capture_epoch = 4
    owner._interface_lock = threading.RLock()
    owner._watcher_batches = batches
    owner._owner = lambda: object()
    owner._admit_projection_selection = lambda _selection: None
    owner._watcher_entry = lambda receipt, **_kwargs: batches.lookup(receipt)
    owner._record_atom_failure = lambda *_args: None
    owner._publish_atom_capture = lambda *_args, **_kwargs: _AtomCapture()

    def retain(_capture):
        owner._capture_epoch += 1

    owner._retain_capture = retain
    monkeypatch.setattr(
        projection, "require_capture_binding", lambda *_args: None
    )
    submission = _AtomSubmission(
        epoch=4,
        selection=selection,
        watcher_receipt=receipt,
        archive=False,
        instance_id="project",
        model_pin=("generation", "model", "descriptor"),
        operation="capture",
        paths=["control/a", "control/b"],
    )
    generation = "00000000-0000-4000-8000-0000000000bb"
    attempt = {
        "watcher_receipt": receipt,
        "generation": generation,
        "submitted_epoch": 4,
        "model_pin": ["generation", "model", "descriptor"],
        "operation": "capture",
        "paths": ["control/a", "control/b"],
    }

    def scope(value, **changes):
        defaults = {
            "watcher_commit": Mock(model_dump=lambda **_kwargs: value),
            "events": [],
            "directories": set(),
            "full": False,
            "archive": False,
            "selection": None,
        }
        return _AtomProofScope(**(defaults | changes))

    lookup = batches.lookup

    def locked_lookup(value):
        assert owner._interface_lock._is_owned()
        return lookup(value)

    monkeypatch.setattr(batches, "lookup", locked_lookup)
    with pytest.raises(ValueError, match="proof is unavailable"):
        owner.atom_basis(scope(attempt))
    owner._publish_atom_capture = lambda *_args, **_kwargs: (
        _ for _ in ()
    ).throw(ValueError("failed after DB stage"))
    with pytest.raises(ValueError, match="failed after DB stage"):
        owner.publish_atoms(
            submission,
            _AtomCapture(deferred_archives=None),
            generation=generation,
        )
    with pytest.raises(ValueError, match="proof is unavailable"):
        owner.atom_basis(scope(attempt))
    owner._publish_atom_capture = lambda *_args, **_kwargs: _AtomCapture()
    owner.publish_atoms(
        submission,
        _AtomCapture(deferred_archives=None),
        generation=generation,
    )
    assert owner.atom_basis(scope(attempt)) == {
        "watcher_commit": attempt | {"accepted_epoch": 5}
    }
    proof_copy = owner.atom_basis(scope(attempt))
    proof_copy["watcher_commit"]["paths"].reverse()
    assert (
        owner.atom_basis(scope(attempt))["watcher_commit"]["paths"]
        == attempt["paths"]
    )
    owner._projection_selection = _ManifestIdentity(manifest_sha256="other")
    with pytest.raises(ValueError, match="proof is unavailable"):
        owner.atom_basis(scope(attempt))
    owner._projection_selection = selection
    submission.epoch = 5
    with pytest.raises(ValueError, match="already committed"):
        owner.publish_atoms(
            submission,
            _AtomCapture(deferred_archives=None),
            generation=generation,
        )
    assert (
        owner.atom_basis(scope(attempt))["watcher_commit"]["accepted_epoch"]
        == 5
    )
    with pytest.raises(ValueError, match="proof is unavailable"):
        owner.atom_basis(
            scope(attempt | {"paths": list(reversed(attempt["paths"]))})
        )
    with pytest.raises(ValueError, match="Mixed"):
        owner.atom_basis(scope(attempt, full=True))
    with owner._interface_lock:
        batches.acknowledge(receipt, "completed")
    with pytest.raises(ValueError, match="stale"):
        owner.atom_basis(scope(attempt))


def test_current_ack_does_not_prune_history_after_sql_commit(
    tmp_path, monkeypatch
):
    import datetime as dt

    now = dt.datetime(2030, 1, 1, tzinfo=dt.UTC)
    monkeypatch.setattr(RetainedHistory, "_now", staticmethod(lambda: now))
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    owner = history.batch_owner(selection, owner_epoch=EPOCH)
    entry = owner.admit(
        {
            "instance_id": "project",
            "manifest_sha256": "manifest",
            "owner_epoch": EPOCH,
            "delivery_sequence": 1,
            "batch_id": BATCH,
            "events": [
                {
                    "operation": "create",
                    "old_path": None,
                    "new_path": "control/a",
                }
            ],
        }
    )
    original = history._path.read_bytes()
    entry["sql_state"] = "committed"
    now += dt.timedelta(hours=49)
    owner.acknowledge(entry["receipt"], "completed")
    assert history._path.read_bytes() == original
    assert len(history._read()) == 1


def test_selected_pending_snapshot_fences_shared_handoff_after_history_loss(
    tmp_path, successor
):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    history._write([])
    old = selected_observation_owner(selection, "old", launch_id=EPOCH)
    witness = old.seal_continuation("handoff", successor)
    continuation = {
        "handoff_id": "handoff",
        "predecessor_catalog": "old",
        "predecessor_launch_id": EPOCH,
        "successor": successor,
        "witness": witness,
    }
    child = selected_observation_owner(
        selection,
        "new",
        launch_id="00000000-0000-4000-8000-0000000000ac",
        model_pin=("p", "m", "d"),
        continuation=continuation,
        continuity_authority=old.continuity_handle,
    )
    history._path.unlink()
    with pytest.raises(Exception, match="history unavailable"):
        child("project", "new", 0, "startup")
    assert old.continuity_status() == {"state": "fenced"}
    history._path.write_bytes(b"")
    with pytest.raises(Exception, match="history unavailable"):
        selected_observation_owner(
            selection,
            "new",
            launch_id="00000000-0000-4000-8000-0000000000ad",
            model_pin=("p", "m", "d"),
            continuation=continuation,
            continuity_authority=old.continuity_handle,
        )


@pytest.mark.parametrize("expire", [False, True])
def test_selected_retry_after_intervening_history_snapshot_does_not_duplicate(
    tmp_path, monkeypatch, expire
):
    import datetime as dt

    now = dt.datetime(2030, 1, 1, tzinfo=dt.UTC)
    monkeypatch.setattr(RetainedHistory, "_now", staticmethod(lambda: now))
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    owner = selected_observation_owner(selection, "catalog", launch_id=EPOCH)
    event = {"operation": "create", "old_path": None, "new_path": "control/a"}

    def deliver():
        return owner(
            "project",
            "catalog",
            1,
            "watcher_batch",
            batch=BATCH,
            owner_epoch=EPOCH,
            delivery_sequence=1,
            events=[event, event],
        )

    initial = deliver()
    assert initial["watcher"][0] == "delta"
    if expire:
        now += dt.timedelta(hours=49)
    intervening = owner("project", "catalog", 1, "change_log")
    retry = deliver()
    assert retry["delivery_receipt"] == initial["delivery_receipt"]
    assert retry["watcher"] == intervening["watcher"]
    assert retry["watcher"][0] == "snapshot"
    assert len(retry["watcher"][1]) == (0 if expire else 2)
    assert len(WatcherChangeLog(tmp_path)._read()) == (0 if expire else 2)


def test_current_rebind_does_not_prune_even_after_expiry(
    tmp_path, monkeypatch
):
    import datetime as dt

    now = dt.datetime(2030, 1, 1, tzinfo=dt.UTC)
    monkeypatch.setattr(RetainedHistory, "_now", staticmethod(lambda: now))
    base = {
        "root": tmp_path,
        "control_root": tmp_path / "control",
        "control_relative": "control",
        "instance_id": "project",
    }
    old = _WatcherSelection(**base, manifest_sha256="old")
    new = _WatcherSelection(**base, manifest_sha256="new")
    history = WatcherChangeLog(tmp_path)
    owner = history.batch_owner(old, owner_epoch=EPOCH)
    entry = owner.admit(
        {
            "instance_id": "project",
            "manifest_sha256": "old",
            "owner_epoch": EPOCH,
            "delivery_sequence": 1,
            "batch_id": BATCH,
            "events": [
                {
                    "operation": "create",
                    "old_path": None,
                    "new_path": "control/a",
                }
            ],
        }
    )
    original = history._path.read_bytes()
    now += dt.timedelta(hours=49)
    rebound = owner.rebind(entry["receipt"], new)
    assert history._path.read_bytes() == original
    assert len(rebound["rows"]) == 1


def test_old_owner_observation_loss_permanently_fences_continuity(
    tmp_path, successor
):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    history = WatcherChangeLog(tmp_path)
    history._path.parent.mkdir(parents=True, exist_ok=True)
    history._path.write_bytes(b"")
    owner = selected_observation_owner(selection, "old", launch_id=EPOCH)
    history._path.unlink()
    with pytest.raises(Exception, match="history unavailable"):
        owner("project", "old", 1, "change_log")
    history._path.write_bytes(b"")
    assert owner.continuity_status() == {"state": "fenced"}
    with pytest.raises(Exception, match="cannot be sealed"):
        owner.seal_continuation("handoff", successor)
    assert owner("project", "old", 1, "live_runs")["live_runs"] == ()


@pytest.mark.parametrize("state", ["unknown", "committed"])
def test_rebind_snapshot_refresh_refuses_unresolved_outcome(tmp_path, state):
    base = {
        "root": tmp_path,
        "control_root": tmp_path / "control",
        "control_relative": "control",
        "instance_id": "project",
    }
    old = _WatcherSelection(**base, manifest_sha256="old")
    new = _WatcherSelection(**base, manifest_sha256="new")
    history = WatcherChangeLog(tmp_path)
    owner = history.batch_owner(old, owner_epoch=EPOCH)
    entry = owner.admit(
        {
            "instance_id": "project",
            "manifest_sha256": "old",
            "owner_epoch": EPOCH,
            "delivery_sequence": 1,
            "batch_id": BATCH,
            "events": [
                {
                    "operation": "create",
                    "old_path": None,
                    "new_path": "control/a",
                }
            ],
        }
    )
    rebound = owner.rebind(entry["receipt"], new)
    import datetime as dt
    from unittest.mock import patch

    with patch.object(
        RetainedHistory,
        "_now",
        return_value=dt.datetime.now(dt.UTC) + dt.timedelta(hours=49),
    ):
        owner.verified_rows()
    owner.note_mirror()
    rebound["sql_state"] = state
    with pytest.raises(Exception, match="resolved before Manifest rebind"):
        owner.rebind(rebound["receipt"], new)
    assert owner.active is rebound


def test_selected_crossings_bind_snapshot_to_active_delivery(tmp_path):
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    owner = selected_observation_owner(selection, "catalog", launch_id=EPOCH)
    history = WatcherChangeLog(tmp_path)

    def observe(epoch, sequence, *events):
        return owner(
            "project",
            "catalog",
            epoch,
            "watcher_batch",
            batch=f"00000000-0000-4000-8000-{sequence:012d}",
            owner_epoch=EPOCH,
            delivery_sequence=sequence,
            events=list(events),
        )

    def complete(delivery):
        receipt = delivery["delivery_receipt"]
        owner.mark_sql_state(receipt, "committed")
        owner.ack(receipt, "completed")

    update = {
        "operation": "update",
        "old_path": None,
        "new_path": "control/a.md",
    }
    ordinary = observe(1, 1, update)
    assert ordinary["watcher"][0] == "delta"
    complete(ordinary)

    incoming = {
        "operation": "move",
        "old_path": "outside/a.md",
        "new_path": "control/a.md",
    }
    outgoing = {
        "operation": "move",
        "old_path": "control/a.md",
        "new_path": "outside/a.md",
    }
    first = observe(2, 2, incoming, update, update)
    durable = history._path.read_bytes()
    retry = observe(3, 2, incoming, update, update)
    assert retry["basis"] == ("project", "catalog", 3, "watcher_batch")
    assert retry["delivery_receipt"] == first["delivery_receipt"]
    assert (
        retry["watcher"] == first["watcher"] == ("snapshot", history._read())
    )
    assert history._path.read_bytes() == durable
    rows = first["watcher"][1]
    assert [row["operation"] for row in rows] == [
        "update",
        "create",
        "update",
        "update",
    ]
    assert (rows[1]["old_path"], rows[1]["new_path"]) == (None, "control/a.md")
    assert rows[-1] == rows[-2]
    with pytest.raises(
        Exception, match="Watcher history unavailable"
    ) as failure:
        observe(2, 2, incoming, update, update)
    assert "Atom epoch is stale" in str(failure.value.__cause__)
    with pytest.raises(Exception, match="Watcher history unavailable"):
        observe(4, 3, outgoing)

    owner.mark_sql_state(first["delivery_receipt"], "unknown")
    assert "watcher" not in observe(3, 2, incoming, update, update)
    complete(first)
    assert "watcher" not in observe(3, 2, incoming, update, update)
    assert history._path.read_bytes() == durable

    second = observe(4, 3, outgoing)
    assert second["watcher"] == ("snapshot", history._read())
    row = second["watcher"][1][-1]
    assert (row["operation"], row["old_path"], row["new_path"]) == (
        "remove",
        "control/a.md",
        None,
    )
    complete(second)
    with pytest.raises(Exception, match="Watcher history unavailable"):
        observe(4, 2, incoming, update, update)


@pytest.mark.parametrize("expire", [False, True])
def test_selected_crossing_retry_after_owner_mirror_refresh(
    tmp_path, monkeypatch, expire
):
    from datetime import datetime, timedelta, timezone

    now = datetime(2030, 1, 1, tzinfo=timezone.utc)
    monkeypatch.setattr(RetainedHistory, "_now", staticmethod(lambda: now))
    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    owner = selected_observation_owner(selection, "catalog", launch_id=EPOCH)
    events = [
        {
            "operation": "rename",
            "old_path": "outside/a",
            "new_path": "control/a",
        }
    ]
    delivery = {
        "batch": BATCH,
        "events": events,
        "owner_epoch": EPOCH,
        "delivery_sequence": 1,
    }
    history = WatcherChangeLog(tmp_path)
    first = owner("project", "catalog", 2, "watcher_batch", **delivery)
    assert first["watcher"][0] == "snapshot"
    if expire:
        now += timedelta(hours=49)
    refreshed = owner("project", "catalog", 2, "change_log")
    durable = history._path.read_bytes()
    assert refreshed["watcher"] == (
        "snapshot",
        [] if expire else first["watcher"][1],
    )
    with pytest.raises(
        Exception, match="Watcher history unavailable"
    ) as failure:
        owner("project", "catalog", 1, "watcher_batch", **delivery)
    assert "Atom epoch is stale" in str(failure.value.__cause__)
    for epoch in (3, 4):
        retry = owner("project", "catalog", epoch, "watcher_batch", **delivery)
        assert retry["basis"] == ("project", "catalog", epoch, "watcher_batch")
        assert retry["delivery_receipt"] == first["delivery_receipt"]
        assert retry["watcher"] == refreshed["watcher"]
        assert history._path.read_bytes() == durable
    with pytest.raises(
        Exception, match="Watcher history unavailable"
    ) as failure:
        owner("project", "catalog", 3, "watcher_batch", **delivery)
    assert "Atom epoch is stale" in str(failure.value.__cause__)
