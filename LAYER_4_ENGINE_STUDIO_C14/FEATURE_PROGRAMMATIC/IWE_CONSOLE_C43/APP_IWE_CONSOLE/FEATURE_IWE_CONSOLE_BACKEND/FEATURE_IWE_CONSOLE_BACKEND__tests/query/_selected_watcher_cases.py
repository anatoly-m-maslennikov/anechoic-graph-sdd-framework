"""Exercise selected Workbench publication through the owned fixtures."""

import json
from pathlib import Path
from unittest.mock import Mock
from uuid import uuid4
import pytest
from pydantic import BaseModel
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write import KernelWriteError
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
    kernel_client as kernel_module,
    selected_publication as publication_module,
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


class _WatcherSelection(BaseModel):
    root: Path
    control_relative: Path
    instance_id: str
    manifest_sha256: str


def selected_observation_coverage_and_watch_retry(tmp_path):
    launch_id = str(uuid4())
    batch = str(uuid4())
    owner = publication_module.selected_observation_owner(
        _WatcherSelection(
            root=tmp_path,
            instance_id="project",
            control_relative=Path("control"),
            manifest_sha256="1" * 64,
        ),
        "catalog",
        launch_id=launch_id,
    )
    startup = owner("project", "catalog", 0, "startup")
    assert startup["watcher"] == ("snapshot", [])
    assert "live_runs" not in startup
    event = {
        "operation": "move",
        "old_path": "control/source/a.md",
        "new_path": "control/target/a.md",
    }
    first = owner(
        "project",
        "catalog",
        1,
        "watcher_batch",
        batch=batch,
        events=[event],
        owner_epoch=launch_id,
        delivery_sequence=1,
    )
    again = owner(
        "project",
        "catalog",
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
        "catalog",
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
    _check_selected_observations(owner, rows, tmp_path)


def watcher_commit_checks_same_upload_after_transport_failure():
    upload = Mock()
    receipt = {"accepted": True}
    upload.commit.side_effect = [KernelWriteError("transport"), receipt]
    assert publication_module._commit_watcher(upload) is receipt
    assert upload.commit.call_count == 2

    upload.reset_mock()
    upload.commit.side_effect = [
        KernelWriteError("transport"),
        KernelWriteError(
            "consumed", receipt={"code": "publication_state_conflict"}
        ),
    ]
    with pytest.raises(publication_module.WatcherCommitUnconfirmed):
        publication_module._commit_watcher(upload)
    assert upload.commit.call_count == 2


def unconfirmed_watcher_reconciles_without_another_delta(tmp_path):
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
        side_effect=publication_module.WatcherCommitUnconfirmed("unknown")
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
    with pytest.raises(publication_module.WatcherCommitUnconfirmed):
        client.source_events(
            batch, atom_source=True, watcher_batch_id=batch_id
        )
    client.source_events(batch, atom_source=True, watcher_batch_id=batch_id)
    client._publish_watched_atoms.assert_called_once_with(
        batch, watcher_receipt=receipt
    )
    client.publish_pending_atoms.assert_called_once_with(full=True)
    client._rebuild_selected.assert_called_once_with(
        "change_log", watcher_receipt=receipt
    )
    client._publication.admit_watcher.assert_called_once_with(
        batch_id, batch, 1
    )
    client._publication.acknowledge_watcher.assert_called_once_with(
        receipt, "completed"
    )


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


def _check_selected_observations(owner, rows, tmp_path):
    receipt = owner("project", "catalog", 2, "all")
    assert receipt["watcher"] == ("snapshot", rows)
    assert receipt["live_runs"] == receipt["runtime_diagnostics"] == ()
    facts = [
        json.loads(frame)
        for frame in publication_module._observation_frames(receipt)
    ]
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
        owner("foreign", "catalog", 2, "all")
    (history,) = tmp_path.rglob("watcher-change-log.ndjson")
    history.write_text("malformed\n")
    with pytest.raises(
        WorkbenchUnavailableError, match="Watcher history unavailable"
    ):
        owner("project", "catalog", 2, "change_log")
    runtime = owner("project", "catalog", 2, "runtime_diagnostics")
    assert "live_runs" not in runtime
    assert runtime["runtime_diagnostics"] == ()
