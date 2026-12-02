"""Exercise watcher history behavior with owned Project fixtures."""

import pytest
from FEATURE_PROGRAMMATIC.watcher_history.watcher_history import (
    _successor_binding as successor_binding,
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


def selected_continuation_retains_rows_and_failed_startup_is_retryable(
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


def selected_continuation_distinguishes_absent_from_present_empty(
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


def selected_continuation_defers_retention_until_startup_commit(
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


def continuation_binds_real_successor_selection_and_model(tmp_path):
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


def continuity_rotation_is_independent_per_project(tmp_path, monkeypatch):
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
        "FEATURE_PROGRAMMATIC.watcher_history._selected_continuity._successor_binding",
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
