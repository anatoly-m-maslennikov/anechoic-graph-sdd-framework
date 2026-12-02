"""Exercise watcher history behavior with owned Project fixtures."""

import pytest
from FEATURE_PROGRAMMATIC.watcher_history.watcher_history import (
    selected_observation_owner,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
    WatcherChangeLog,
)

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__tests._watcher_batch_case_support import (
    EPOCH,
    BATCH,
    _WatcherSelection,
)


def admission_keeps_equal_observations_and_reuses_only_batch_id(tmp_path):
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


def admission_projects_boundary_without_inventing_events(tmp_path):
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


def uncertain_append_refuses_refresh_or_replay(tmp_path, monkeypatch):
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


def current_owner_fences_deleted_formerly_present_history(tmp_path):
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


def current_owner_distinguishes_known_empty_from_disappearance(tmp_path):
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


def current_delivery_lifecycle_binds_epoch_and_bounded_receipts(tmp_path):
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
    _check_next_current_delivery(owner, request)
    assert len(history._read()) == 4
    assert set(owner.tombstone) == {
        "receipt",
        "original_receipt",
        "sql_state",
        "delivery_state",
    }


def current_unknown_reconciliation_refuses_missing_history(tmp_path):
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


def current_watcher_requires_epoch_bound_at_owner_start(tmp_path):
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


def old_owner_observation_loss_permanently_fences_continuity(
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


def _check_next_current_delivery(owner, request):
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
