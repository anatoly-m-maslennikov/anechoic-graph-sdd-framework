"""Check watcher delivery and continuity through the existing owner APIs."""

import pytest

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__tests import (
    _watcher_current_delivery_cases,
    _watcher_rebind_cases,
    _watcher_continuation_cases,
    _watcher_continuity_fence_cases,
    _watcher_selected_delivery_cases,
    _watcher_atom_proof_cases,
    _watcher_crossing_cases,
)


@pytest.fixture
def successor(tmp_path, monkeypatch):
    root = tmp_path.stat()
    binding = {
        "selection_sha256": "selection",
        "manifest_sha256": "manifest",
        "model_fingerprint": "model",
        "model_descriptor_sha256": "descriptor",
        "structure_sha256": "structure",
        "catalog_generation": "new",
        "root_device": root.st_dev,
        "root_inode": root.st_ino,
    }
    monkeypatch.setattr(
        "FEATURE_PROGRAMMATIC.watcher_history._selected_continuity._successor_binding",
        lambda *_args: binding,
    )
    return binding


def test_admission_keeps_equal_observations_and_reuses_only_batch_id(tmp_path):
    _watcher_current_delivery_cases.admission_keeps_equal_observations_and_reuses_only_batch_id(
        tmp_path
    )


def test_admission_projects_boundary_without_inventing_events(tmp_path):
    _watcher_current_delivery_cases.admission_projects_boundary_without_inventing_events(
        tmp_path
    )


def test_uncertain_append_refuses_refresh_or_replay(tmp_path, monkeypatch):
    _watcher_current_delivery_cases.uncertain_append_refuses_refresh_or_replay(
        tmp_path, monkeypatch
    )


def test_rebind_has_freshness_witness_and_does_not_append(tmp_path):
    _watcher_rebind_cases.rebind_has_freshness_witness_and_does_not_append(
        tmp_path
    )


@pytest.mark.parametrize("state", ["unknown", "committed", "marker"])
def test_current_rebind_fences_prior_outcome_and_keeps_same_binding(
    tmp_path, state
):
    _watcher_rebind_cases.current_rebind_fences_prior_outcome_and_keeps_same_binding(
        tmp_path, state
    )


def test_selected_continuation_retains_rows_and_failed_startup_is_retryable(
    tmp_path, successor
):
    _watcher_continuation_cases.selected_continuation_retains_rows_and_failed_startup_is_retryable(
        tmp_path, successor
    )


def test_selected_continuation_detects_deleted_history(tmp_path, successor):
    _watcher_continuity_fence_cases.selected_continuation_detects_deleted_history(
        tmp_path, successor
    )


@pytest.mark.parametrize("present", [False, True])
def test_selected_continuation_distinguishes_absent_from_present_empty(
    tmp_path, present, successor
):
    _watcher_continuation_cases.selected_continuation_distinguishes_absent_from_present_empty(
        tmp_path, present, successor
    )


def test_selected_continuation_rejects_foreign_binding(tmp_path, successor):
    _watcher_continuity_fence_cases.selected_continuation_rejects_foreign_binding(
        tmp_path, successor
    )


def test_selected_owner_fences_external_change_during_append(
    tmp_path, monkeypatch, successor
):
    _watcher_continuity_fence_cases.selected_owner_fences_external_change_during_append(
        tmp_path, monkeypatch, successor
    )


def test_selected_continuation_defers_retention_until_startup_commit(
    tmp_path, successor
):
    _watcher_continuation_cases.selected_continuation_defers_retention_until_startup_commit(
        tmp_path, successor
    )


def test_independent_observation_does_not_read_watcher_history(tmp_path):
    _watcher_selected_delivery_cases.independent_observation_does_not_read_watcher_history(
        tmp_path
    )


def test_selected_owner_latches_failed_postwrite_read(tmp_path, monkeypatch):
    _watcher_continuity_fence_cases.selected_owner_latches_failed_postwrite_read(
        tmp_path, monkeypatch
    )


def test_continuation_binds_real_successor_selection_and_model(tmp_path):
    _watcher_continuation_cases.continuation_binds_real_successor_selection_and_model(
        tmp_path
    )


def test_current_owner_fences_deleted_formerly_present_history(tmp_path):
    _watcher_current_delivery_cases.current_owner_fences_deleted_formerly_present_history(
        tmp_path
    )


def test_current_owner_distinguishes_known_empty_from_disappearance(tmp_path):
    _watcher_current_delivery_cases.current_owner_distinguishes_known_empty_from_disappearance(
        tmp_path
    )


@pytest.mark.parametrize("carrier", ["root", "control", "outside"])
def test_current_rebind_accepts_only_governed_manifest_placements(
    tmp_path, carrier
):
    _watcher_rebind_cases.current_rebind_accepts_only_governed_manifest_placements(
        tmp_path, carrier
    )


def test_current_delivery_lifecycle_binds_epoch_and_bounded_receipts(tmp_path):
    _watcher_current_delivery_cases.current_delivery_lifecycle_binds_epoch_and_bounded_receipts(
        tmp_path
    )


def test_selected_delivery_ack_retains_no_rows_and_never_regresses(tmp_path):
    _watcher_selected_delivery_cases.selected_delivery_ack_retains_no_rows_and_never_regresses(
        tmp_path
    )


def test_current_unknown_reconciliation_refuses_missing_history(tmp_path):
    _watcher_current_delivery_cases.current_unknown_reconciliation_refuses_missing_history(
        tmp_path
    )


@pytest.mark.parametrize("selected", [False, True])
def test_terminal_fence_holds_epoch_and_reports_recorded_sql_state(
    tmp_path, selected
):
    _watcher_selected_delivery_cases.terminal_fence_holds_epoch_and_reports_recorded_sql_state(
        tmp_path, selected
    )


def test_current_watcher_requires_epoch_bound_at_owner_start(tmp_path):
    _watcher_current_delivery_cases.current_watcher_requires_epoch_bound_at_owner_start(
        tmp_path
    )


def test_continuity_rotation_is_independent_per_project(tmp_path, monkeypatch):
    _watcher_continuation_cases.continuity_rotation_is_independent_per_project(
        tmp_path, monkeypatch
    )


def test_current_atom_proof_requires_completed_exact_active_attempt(
    tmp_path, monkeypatch
):
    _watcher_atom_proof_cases.current_atom_proof_requires_completed_exact_active_attempt(
        tmp_path, monkeypatch
    )


def test_current_ack_does_not_prune_history_after_sql_commit(
    tmp_path, monkeypatch
):
    _watcher_rebind_cases.current_ack_does_not_prune_history_after_sql_commit(
        tmp_path, monkeypatch
    )


def test_selected_pending_snapshot_fences_shared_handoff_after_history_loss(
    tmp_path, successor
):
    _watcher_selected_delivery_cases.selected_pending_snapshot_fences_shared_handoff_after_history_loss(
        tmp_path, successor
    )


@pytest.mark.parametrize("expire", [False, True])
def test_selected_retry_after_intervening_history_snapshot_does_not_duplicate(
    tmp_path, monkeypatch, expire
):
    _watcher_selected_delivery_cases.selected_retry_after_intervening_history_snapshot_does_not_duplicate(
        tmp_path, monkeypatch, expire
    )


def test_current_rebind_does_not_prune_even_after_expiry(
    tmp_path, monkeypatch
):
    _watcher_rebind_cases.current_rebind_does_not_prune_even_after_expiry(
        tmp_path, monkeypatch
    )


def test_old_owner_observation_loss_permanently_fences_continuity(
    tmp_path, successor
):
    _watcher_current_delivery_cases.old_owner_observation_loss_permanently_fences_continuity(
        tmp_path, successor
    )


@pytest.mark.parametrize("state", ["unknown", "committed"])
def test_rebind_snapshot_refresh_refuses_unresolved_outcome(tmp_path, state):
    _watcher_rebind_cases.rebind_snapshot_refresh_refuses_unresolved_outcome(
        tmp_path, state
    )


def test_selected_crossings_bind_snapshot_to_active_delivery(tmp_path):
    _watcher_crossing_cases.selected_crossings_bind_snapshot_to_active_delivery(
        tmp_path
    )


@pytest.mark.parametrize("expire", [False, True])
def test_selected_crossing_retry_after_owner_mirror_refresh(
    tmp_path, monkeypatch, expire
):
    _watcher_crossing_cases.selected_crossing_retry_after_owner_mirror_refresh(
        tmp_path, monkeypatch, expire
    )
