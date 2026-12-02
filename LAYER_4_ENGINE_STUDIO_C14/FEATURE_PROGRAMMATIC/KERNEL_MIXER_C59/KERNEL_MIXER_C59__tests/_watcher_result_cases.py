"""Check watcher history across Current Result refreshes and rollback."""

from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch
from pydantic import BaseModel


@contextmanager
def _transaction(store):
    store._connection.execute("BEGIN TRANSACTION")
    try:
        yield
        store._connection.execute("COMMIT")
    except BaseException:
        store._connection.execute("ROLLBACK")
        raise


class _WatcherSelection(BaseModel):
    root: Path
    control_relative: str | Path
    instance_id: str
    manifest_sha256: str
    control_root: Path | None = None


def _watcher_retry_after_intervening_rebuild(self, *, expire):
    import datetime as dt

    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.native_query_rebuild import (
        NativeQueryRebuild,
    )
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_query_runtime import (
        NativeQueryRuntime,
    )
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
        WatcherChangeLog,
    )

    now = dt.datetime(2030, 1, 1, tzinfo=dt.UTC)
    selection, owner, store = self.selection, self.owner, self.store
    owner._change_log = WatcherChangeLog(selection.root)
    bound = _WatcherSelection(
        root=selection.root,
        control_relative=selection.control_relative,
        instance_id="project",
        manifest_sha256=selection.manifest_sha256,
    )
    epoch = "00000000-0000-4000-8000-0000000000aa"
    owner._watcher_batches = owner._change_log.batch_owner(
        bound, owner_epoch=epoch
    )
    event = {
        "operation": "create",
        "old_path": None,
        "new_path": "_anechoic_test/a",
    }
    request = {
        "instance_id": "project",
        "manifest_sha256": selection.manifest_sha256,
        "owner_epoch": epoch,
        "delivery_sequence": 1,
        "batch_id": "00000000-0000-4000-8000-000000000001",
        "events": [event, event],
    }
    with patch.object(WatcherChangeLog, "_now", side_effect=lambda: now):
        entry = owner._watcher_batches.admit(request)
        before = owner._change_log._path.read_bytes()
        if expire:
            now += dt.timedelta(hours=49)
        with store._lock, _transaction(store):
            NativeQueryRebuild._rebuild_observations(
                owner, store, "change_log", []
            )
        expected = 0 if expire else 2
        _check_watcher_rebuild(
            self,
            store,
            owner,
            entry,
            expected,
            expire,
            before,
            request,
            NativeQueryRuntime,
        )


def watcher_retry_after_rebuild_uses_snapshot_without_duplicates(
    self,
):
    _watcher_retry_after_intervening_rebuild(self, expire=False)


def watcher_retry_after_rebuild_expiry_uses_retained_snapshot(self):
    _watcher_retry_after_intervening_rebuild(self, expire=True)


def rebind_refreshes_snapshot_after_owner_rebuild_expiry(self):
    import datetime as dt

    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.native_query_rebuild import (
        NativeQueryRebuild,
    )
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_query_runtime import (
        NativeQueryRuntime,
    )
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
        WatcherChangeLog,
    )

    now = dt.datetime(2030, 1, 1, tzinfo=dt.UTC)
    selection, owner, store = self.selection, self.owner, self.store
    owner._change_log = WatcherChangeLog(selection.root)
    common = {
        "root": selection.root,
        "control_root": selection.root / selection.control_relative,
        "control_relative": selection.control_relative,
        "instance_id": "project",
    }
    old = _WatcherSelection(**common, manifest_sha256="old")
    new = _WatcherSelection(**common, manifest_sha256="new")
    epoch = "00000000-0000-4000-8000-0000000000aa"
    batches = owner._watcher_batches = owner._change_log.batch_owner(
        old, owner_epoch=epoch
    )
    event = {
        "operation": "create",
        "old_path": None,
        "new_path": "_anechoic_test/a",
    }
    with patch.object(WatcherChangeLog, "_now", side_effect=lambda: now):
        admitted = batches.admit(
            {
                "instance_id": "project",
                "manifest_sha256": "old",
                "owner_epoch": epoch,
                "delivery_sequence": 1,
                "batch_id": "00000000-0000-4000-8000-000000000001",
                "events": [event, event],
            }
        )
        rebound = batches.rebind(admitted["receipt"], new)
        now += dt.timedelta(hours=49)
        with store._lock, _transaction(store):
            NativeQueryRebuild._rebuild_observations(
                owner, store, "change_log", []
            )
        before = owner._change_log._path.read_bytes()
        _check_rebind_refusal(self, owner, rebound, new, NativeQueryRuntime)
        self.assertEqual(owner._change_log._path.read_bytes(), before)
        self.assertEqual(
            0,
            store._connection.execute(
                "SELECT count(*) FROM ops.change_log"
            ).fetchone()[0],
        )
        _check_rebound_snapshot(
            self,
            batches,
            rebound,
            new,
            store,
            owner,
            before,
            admitted,
            NativeQueryRuntime,
        )


def watcher_rebuild_tracks_expiry_and_refuses_disappeared_history(
    self,
):
    import datetime as dt

    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.native_query_rebuild import (
        NativeQueryRebuild,
    )
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
        WatcherChangeLog,
    )

    now = dt.datetime(2030, 1, 1, tzinfo=dt.UTC)
    selection, owner, store = self.selection, self.owner, self.store
    owner._change_log = WatcherChangeLog(selection.root)
    bound = _WatcherSelection(
        root=selection.root,
        control_relative=selection.control_relative,
        instance_id="project",
        manifest_sha256=selection.manifest_sha256,
    )
    epoch = "00000000-0000-4000-8000-0000000000aa"
    owner._watcher_batches = owner._change_log.batch_owner(
        bound, owner_epoch=epoch
    )
    request = {
        "instance_id": "project",
        "manifest_sha256": selection.manifest_sha256,
        "owner_epoch": epoch,
        "delivery_sequence": 1,
        "batch_id": "00000000-0000-4000-8000-000000000001",
        "events": [
            {
                "operation": "create",
                "old_path": None,
                "new_path": "_anechoic_test/a",
            }
        ],
    }
    with patch.object(WatcherChangeLog, "_now", side_effect=lambda: now):
        first = owner._watcher_batches.admit(request)
        first["sql_state"] = "committed"
        owner._watcher_batches.acknowledge(first["receipt"], "completed")
        now += dt.timedelta(hours=49)
        with store._lock, _transaction(store):
            NativeQueryRebuild._rebuild_observations(
                owner, store, "change_log", []
            )
        self.assertEqual([], owner._change_log._read())
        second = owner._watcher_batches.admit(
            request
            | {
                "delivery_sequence": 2,
                "batch_id": "00000000-0000-4000-8000-000000000002",
            }
        )
        self.assertEqual("active", second["delivery_state"])
        owner._change_log._path.unlink()
        with (
            self.assertRaisesRegex(Exception, "history unavailable"),
            store._lock,
            _transaction(store),
        ):
            NativeQueryRebuild._rebuild_observations(
                owner, store, "change_log", []
            )


def _check_watcher_rebuild(
    self,
    store,
    owner,
    entry,
    expected,
    expire,
    before,
    request,
    NativeQueryRuntime,
):
    self.assertEqual(
        expected,
        store._connection.execute(
            "SELECT count(*) FROM ops.change_log"
        ).fetchone()[0],
    )
    with store._lock, _transaction(store):
        NativeQueryRuntime._stage_watcher_entry(owner, store, entry)
    self.assertEqual(
        expected,
        store._connection.execute(
            "SELECT count(*) FROM ops.change_log"
        ).fetchone()[0],
    )
    if not expire:
        self.assertEqual(before, owner._change_log._path.read_bytes())
    self.assertEqual(request["batch_id"], entry["receipt"]["batch_id"])


def _check_rebind_refusal(self, owner, rebound, new, NativeQueryRuntime):
    from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
        StaleProjectionBasis,
    )

    with patch(
        "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.query_services.native_query_runtime.check_native_manifest"
    ):
        with self.assertRaises(StaleProjectionBasis):
            NativeQueryRuntime._watcher_entry(
                owner, rebound["receipt"], selection=new
            )
        self.assertEqual("uncommitted", rebound["sql_state"])
        rebound["sql_state"] = "unknown"
        with self.assertRaises(ValueError) as refused:
            NativeQueryRuntime._watcher_entry(
                owner, rebound["receipt"], selection=new
            )
        self.assertIs(type(refused.exception), ValueError)
        rebound["sql_state"] = "uncommitted"


def _check_rebound_snapshot(
    self,
    batches,
    rebound,
    new,
    store,
    owner,
    before,
    admitted,
    NativeQueryRuntime,
):
    refreshed = batches.rebind(rebound["receipt"], new)
    self.assertNotEqual(refreshed["receipt"], rebound["receipt"])
    self.assertEqual(refreshed["history_revision"], batches.revision([]))
    self.assertIs(batches.rebind(refreshed["receipt"], new), refreshed)
    self.assertEqual(owner._change_log._path.read_bytes(), before)
    with self.assertRaises(ValueError):
        batches.lookup(rebound["receipt"])
    with store._lock, _transaction(store):
        NativeQueryRuntime._stage_watcher_entry(owner, store, refreshed)
    self.assertEqual(
        0,
        store._connection.execute(
            "SELECT count(*) FROM ops.change_log"
        ).fetchone()[0],
    )
    self.assertEqual(
        admitted["receipt"]["batch_id"],
        refreshed["receipt"]["batch_id"],
    )
