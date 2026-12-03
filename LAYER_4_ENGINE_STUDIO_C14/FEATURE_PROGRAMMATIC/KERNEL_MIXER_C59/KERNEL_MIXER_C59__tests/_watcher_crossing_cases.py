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


def selected_crossings_bind_snapshot_to_active_delivery(tmp_path):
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
    _check_initial_crossing(
        observe, incoming, outgoing, update, first, history, durable
    )
    _finish_crossing_deliveries(
        owner,
        observe,
        incoming,
        outgoing,
        update,
        first,
        complete,
        history,
        durable,
    )


def selected_crossing_retry_after_owner_mirror_refresh(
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
    _check_crossing_refresh(
        owner, delivery, first, refreshed, history, durable
    )


def _check_initial_crossing(
    observe, incoming, outgoing, update, first, history, durable
):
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


def _finish_crossing_deliveries(
    owner,
    observe,
    incoming,
    outgoing,
    update,
    first,
    complete,
    history,
    durable,
):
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


def _check_crossing_refresh(
    owner, delivery, first, refreshed, history, durable
):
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
