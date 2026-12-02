"""Exercise watcher history behavior with owned Project fixtures."""

from unittest.mock import Mock
import pytest
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.watcher_change_log import (
    WatcherChangeLog,
)

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__tests._watcher_batch_case_support import (
    EPOCH,
    BATCH,
    _WatcherSelection,
    _ManifestIdentity,
    _AtomCapture,
    _AtomSubmission,
    _AtomProofScope,
)


def current_atom_proof_requires_completed_exact_active_attempt(
    tmp_path, monkeypatch
):
    owner, batches, selection, receipt = _proof_publication_owner(
        tmp_path, monkeypatch
    )
    submission = _AtomSubmission(
        epoch=4,
        selection=selection,
        watcher_receipt=receipt,
        archive=False,
        instance_id="project",
        model_pin=("generation", "model", "descriptor"),
        operation="capture",
        paths=["control/a", "control/b"],
    )
    generation = "00000000-0000-4000-8000-0000000000bb"
    attempt = {
        "watcher_receipt": receipt,
        "generation": generation,
        "submitted_epoch": 4,
        "model_pin": ["generation", "model", "descriptor"],
        "operation": "capture",
        "paths": ["control/a", "control/b"],
    }

    def scope(value, **changes):
        defaults = {
            "watcher_commit": Mock(model_dump=lambda **_kwargs: value),
            "events": [],
            "directories": set(),
            "full": False,
            "archive": False,
            "selection": None,
        }
        return _AtomProofScope(**(defaults | changes))

    _commit_atom_proof(
        owner, batches, monkeypatch, scope, attempt, submission, generation
    )
    proof_copy = owner.atom_basis(scope(attempt))
    proof_copy["watcher_commit"]["paths"].reverse()
    assert (
        owner.atom_basis(scope(attempt))["watcher_commit"]["paths"]
        == attempt["paths"]
    )
    owner._projection_selection = _ManifestIdentity(manifest_sha256="other")
    with pytest.raises(ValueError, match="proof is unavailable"):
        owner.atom_basis(scope(attempt))
    owner._projection_selection = selection
    submission.epoch = 5
    with pytest.raises(ValueError, match="already committed"):
        owner.publish_atoms(
            submission,
            _AtomCapture(deferred_archives=None),
            generation=generation,
        )
    assert (
        owner.atom_basis(scope(attempt))["watcher_commit"]["accepted_epoch"]
        == 5
    )
    with pytest.raises(ValueError, match="proof is unavailable"):
        owner.atom_basis(
            scope(attempt | {"paths": list(reversed(attempt["paths"]))})
        )
    with pytest.raises(ValueError, match="Mixed"):
        owner.atom_basis(scope(attempt, full=True))
    with owner._interface_lock:
        batches.acknowledge(receipt, "completed")
    with pytest.raises(ValueError, match="stale"):
        owner.atom_basis(scope(attempt))


def _proof_publication_owner(tmp_path, monkeypatch):
    import threading

    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime import (
        native_query_projection as projection,
    )

    selection = _WatcherSelection(
        root=tmp_path,
        control_relative="control",
        instance_id="project",
        manifest_sha256="manifest",
    )
    batches = WatcherChangeLog(tmp_path).batch_owner(
        selection, owner_epoch=EPOCH
    )
    entry = batches.admit(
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
    receipt = entry["receipt"]
    owner = projection.NativeQueryProjection()
    owner.selection = selection
    owner._projection_selection = selection
    owner._inputs = Mock(
        model_generation=("generation", "model", "descriptor"),
        status_domains=None,
    )
    owner._capture_epoch = 4
    owner._interface_lock = threading.RLock()
    owner._watcher_batches = batches
    owner._owner = lambda: object()
    owner._admit_projection_selection = lambda _selection: None
    owner._watcher_entry = lambda receipt, **_kwargs: batches.lookup(receipt)
    owner._record_atom_failure = lambda *_args: None
    owner._publish_atom_capture = lambda *_args, **_kwargs: _AtomCapture()

    def retain(_capture):
        owner._capture_epoch += 1

    owner._retain_capture = retain
    monkeypatch.setattr(
        projection, "require_capture_binding", lambda *_args: None
    )
    return owner, batches, selection, receipt


def _commit_atom_proof(
    owner, batches, monkeypatch, scope, attempt, submission, generation
):
    lookup = batches.lookup

    def locked_lookup(value):
        assert owner._interface_lock._is_owned()
        return lookup(value)

    monkeypatch.setattr(batches, "lookup", locked_lookup)
    with pytest.raises(ValueError, match="proof is unavailable"):
        owner.atom_basis(scope(attempt))
    owner._publish_atom_capture = lambda *_args, **_kwargs: (
        _ for _ in ()
    ).throw(ValueError("failed after DB stage"))
    with pytest.raises(ValueError, match="failed after DB stage"):
        owner.publish_atoms(
            submission,
            _AtomCapture(deferred_archives=None),
            generation=generation,
        )
    with pytest.raises(ValueError, match="proof is unavailable"):
        owner.atom_basis(scope(attempt))
    owner._publish_atom_capture = lambda *_args, **_kwargs: _AtomCapture()
    owner.publish_atoms(
        submission,
        _AtomCapture(deferred_archives=None),
        generation=generation,
    )
    assert owner.atom_basis(scope(attempt)) == {
        "watcher_commit": attempt | {"accepted_epoch": 5}
    }
