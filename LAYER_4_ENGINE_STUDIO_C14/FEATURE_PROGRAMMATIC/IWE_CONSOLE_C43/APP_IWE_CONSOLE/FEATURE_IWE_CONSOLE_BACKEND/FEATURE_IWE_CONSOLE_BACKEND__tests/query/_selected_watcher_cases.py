"""Exercise selected Workbench publication through the owned fixtures."""

import json
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock
from uuid import uuid4
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__shared import (
    NativeProjectSelection,
)
import pytest
from pydantic import BaseModel
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write import KernelWriteError
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
    kernel_client as kernel_module,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution._publication_frames import (
    observation_frames,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.selected_publication import (
    SelectedPublication,
    WatcherCommitUnconfirmed,
    _commit_watcher,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.lifecycle_publication import (
    complete_direct_lifecycle,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__tests.query._selected_publication_fixtures import (
    _creation,
)


class _WatcherBinding(BaseModel):
    selection: NativeProjectSelection
    model_pin: tuple[str, str, str]
    realization_options: None = None


def _bound_watcher(tmp_path):
    model = b'{"model_sha256":"model","module_sources":true}'
    (tmp_path / "model.json").write_bytes(model)
    structure = tmp_path / "structure.json"
    structure.write_text("{}")
    binding = _WatcherBinding(
        selection=NativeProjectSelection(
            root=tmp_path,
            control_root=tmp_path / "control",
            control_relative=Path("control"),
            instance_id="project",
            project_name="Example",
            project_prefix="AN",
            manifest_path=tmp_path / "manifest.md",
            manifest_ref="AN-S-1@1",
            manifest_sha256="1" * 64,
            structure_snapshot=structure,
        ),
        model_pin=(str(tmp_path), "model", sha256(model).hexdigest()),
    )
    publication = SelectedPublication(tmp_path / "kernel.sock", binding)
    return (
        publication._observations,
        publication._startup_generation,
        publication.catalog_id,
    )


def selected_observation_coverage_and_watch_retry(tmp_path):
    owner, launch_id, catalog = _bound_watcher(tmp_path)
    batch = str(uuid4())
    startup = owner("project", catalog, 0, "startup")
    assert startup["watcher"] == ("snapshot", [])
    assert "live_runs" not in startup
    event = {
        "operation": "move",
        "old_path": "control/source/a.md",
        "new_path": "control/target/a.md",
    }
    first = owner(
        "project",
        catalog,
        1,
        "watcher_batch",
        batch=batch,
        events=[event],
        owner_epoch=launch_id,
        delivery_sequence=1,
    )
    again = owner(
        "project",
        catalog,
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
        catalog,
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
    _check_selected_observations(owner, rows, tmp_path, catalog)


def watcher_commit_checks_same_upload_after_transport_failure():
    upload = Mock()
    upload.commit.side_effect = KernelWriteError("transport")
    with pytest.raises(WatcherCommitUnconfirmed):
        _commit_watcher(upload)
    assert upload.commit.call_count == 1

    refused = Mock()
    refused.commit.side_effect = KernelWriteError(
        "refused", outcome_unknown=False
    )
    with pytest.raises(KernelWriteError):
        _commit_watcher(refused)
    assert refused.commit.call_count == 1

    separate = Mock()
    separate.commit.return_value = {"accepted": True}
    assert _commit_watcher(separate) == {"accepted": True}
    assert separate.commit.call_count == 1


def unconfirmed_watcher_remains_fenced(tmp_path):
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
        side_effect=WatcherCommitUnconfirmed("unknown")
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
    with pytest.raises(WatcherCommitUnconfirmed):
        client.source_events(
            batch, atom_source=True, watcher_batch_id=batch_id
        )
    with pytest.raises(WorkbenchUnavailableError):
        client.source_events(
            batch, atom_source=True, watcher_batch_id=batch_id
        )
    client._publish_watched_atoms.assert_called_once_with(
        batch, watcher_receipt=receipt
    )
    client.publish_pending_atoms.assert_not_called()
    client._rebuild_selected.assert_not_called()
    client._publication.admit_watcher.assert_called_once_with(
        batch_id, batch, 1
    )
    client._publication.acknowledge_watcher.assert_not_called()


def partial_direct_effect_reaches_the_tool_receipt():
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


def _check_selected_observations(owner, rows, tmp_path, catalog):
    receipt = owner("project", catalog, 2, "all")
    assert receipt["watcher"] == ("snapshot", rows)
    assert receipt["live_runs"] == receipt["runtime_diagnostics"] == ()
    facts = [json.loads(frame) for frame in observation_frames(receipt)]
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
        owner("foreign", catalog, 2, "all")
    (history,) = tmp_path.rglob("watcher-change-log.ndjson")
    history.write_text("malformed\n")
    with pytest.raises(
        WorkbenchUnavailableError, match="Watcher history unavailable"
    ):
        owner("project", catalog, 2, "change_log")
    runtime = owner("project", catalog, 2, "runtime_diagnostics")
    assert "live_runs" not in runtime
    assert runtime["runtime_diagnostics"] == ()


def continuation_refuses_unknown_publication_before_watcher_ack():
    process = Mock()
    process.poll.return_value = 0
    publication = Mock(outcome_unknown=True)
    client = kernel_module.KernelClient(
        None,
        (process, None),
        None,
        None,
        None,
        None,
        None,
        None,
        publication=publication,
    )
    client._selected_watcher = ["receipt", "uncommitted", False]
    with pytest.raises(
        WorkbenchUnavailableError, match="outcome is unresolved"
    ):
        client.selected_continuation("selection", "root")
    publication.acknowledge_watcher.assert_not_called()
    publication.prepare_continuation.assert_not_called()
    publication.outcome_unknown = False
    client.selected_continuation("selection", "root")
    publication.acknowledge_watcher.assert_called_once_with(
        "receipt", "fenced"
    )
    publication.prepare_continuation.assert_called_once_with(
        "selection", "root"
    )
