"""Exercise watcher history behavior with owned Project fixtures."""

import pytest
from FEATURE_PROGRAMMATIC.watcher_history.watcher_history import (
    WatcherChangeLog as RetainedHistory,
    _verified_history_file as verified_history_file,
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


def selected_continuation_detects_deleted_history(tmp_path, successor):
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


def selected_continuation_rejects_foreign_binding(tmp_path, successor):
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


def selected_owner_fences_external_change_during_append(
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


def selected_owner_latches_failed_postwrite_read(tmp_path, monkeypatch):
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
        "FEATURE_PROGRAMMATIC.watcher_history._selected_continuity._verified_history_file",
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
