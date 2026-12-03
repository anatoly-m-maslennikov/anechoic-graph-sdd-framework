"""Exercise watcher history behavior with owned Project fixtures."""

import pytest
from FEATURE_PROGRAMMATIC.watcher_history.watcher_history import (
    WatcherChangeLog as RetainedHistory,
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


def independent_observation_does_not_read_watcher_history(tmp_path):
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


def selected_delivery_ack_retains_no_rows_and_never_regresses(tmp_path):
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
    _check_next_selected_delivery(owner, deliver)
    assert len(WatcherChangeLog(tmp_path)._read()) == 4


def terminal_fence_holds_epoch_and_reports_recorded_sql_state(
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


def selected_pending_snapshot_fences_shared_handoff_after_history_loss(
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


def selected_retry_after_intervening_history_snapshot_does_not_duplicate(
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


def _check_next_selected_delivery(owner, deliver):
    second = deliver(2, "00000000-0000-4000-8000-000000000002")
    owner.mark_sql_state(second["delivery_receipt"], "committed")
    owner.ack(second["delivery_receipt"], "completed")
    with pytest.raises(Exception, match="history unavailable"):
        deliver(1)
