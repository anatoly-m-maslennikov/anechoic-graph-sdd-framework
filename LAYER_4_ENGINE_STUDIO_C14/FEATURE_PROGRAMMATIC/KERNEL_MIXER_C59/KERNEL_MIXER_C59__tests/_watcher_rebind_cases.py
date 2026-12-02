"""Exercise watcher history behavior with owned Project fixtures."""

from unittest.mock import Mock
import pytest
from FEATURE_PROGRAMMATIC.watcher_history.watcher_history import (
    WatcherChangeLog as RetainedHistory,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
    WatcherChangeLog,
)

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__tests._watcher_batch_case_support import (
    EPOCH,
    BATCH,
    _WatcherSelection,
)


def rebind_has_freshness_witness_and_does_not_append(tmp_path):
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


def current_rebind_fences_prior_outcome_and_keeps_same_binding(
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


def current_rebind_accepts_only_governed_manifest_placements(
    tmp_path, carrier
):
    owner, selection = _manifest_rebind_owner(tmp_path, carrier)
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


def current_ack_does_not_prune_history_after_sql_commit(tmp_path, monkeypatch):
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


def current_rebind_does_not_prune_even_after_expiry(tmp_path, monkeypatch):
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


def rebind_snapshot_refresh_refuses_unresolved_outcome(tmp_path, state):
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


def _manifest_rebind_owner(tmp_path, carrier):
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
    return owner, selection
