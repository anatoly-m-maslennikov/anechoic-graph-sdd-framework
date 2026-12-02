"""Check rollback of the watcher mirror and affected Results."""

from types import MethodType, SimpleNamespace
from unittest.mock import Mock, patch

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_process_client__pub import (
    capture_project,
)

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__tests._watcher_result_cases import (
    _WatcherSelection,
)


def watcher_history_rolls_back_with_atom_results_and_reconciles(self):
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_query_runtime import (
        NativeQueryRuntime,
    )
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
        WatcherChangeLog,
    )

    selection, owner, store = self.selection, self.owner, self.store
    owner._workspaces = SimpleNamespace(replace_result_ids=Mock())
    owner._capture = owner._project(store, capture=capture_project(selection))
    owner._change_log = WatcherChangeLog(selection.root)
    event = {
        "operation": "create",
        "old_path": None,
        "new_path": f"{selection.control_relative}/AN-S-3--new.md",
    }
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
    entry = owner._watcher_batches.admit(
        {
            "instance_id": "project",
            "manifest_sha256": selection.manifest_sha256,
            "owner_epoch": epoch,
            "delivery_sequence": 1,
            "batch_id": "00000000-0000-4000-8000-000000000001",
            "events": [event],
        }
    )
    owner._stage_watcher_entry = MethodType(
        NativeQueryRuntime._stage_watcher_entry, owner
    )
    affected = store.run("SELECT new_path FROM change_log")
    self._write_atom(
        selection.control_root / "AN-S-3--new.md", "New", atom_id="AN-S-3"
    )
    capture = capture_project(selection)
    original = store.prepare_result_rebuild

    def fail(*args, **kwargs):
        original(*args, **kwargs)
        raise ValueError("injected result refresh failure")

    with (
        patch.object(store, "prepare_result_rebuild", side_effect=fail),
        self.assertRaisesRegex(ValueError, "injected result refresh failure"),
    ):
        owner._publish_atom_capture(store, capture, selection, watcher=entry)
    self.assertEqual("unknown", entry["sql_state"])
    self.assertEqual([], store.page(affected["query_id"], 0)["rows"])
    self.assertEqual(1, len(owner._change_log._read()))
    owner._capture = owner._publish_atom_capture(
        store, capture, selection, watcher=entry
    )
    self.assertEqual(
        [[event["new_path"]]], store.page(affected["query_id"], 0)["rows"]
    )
