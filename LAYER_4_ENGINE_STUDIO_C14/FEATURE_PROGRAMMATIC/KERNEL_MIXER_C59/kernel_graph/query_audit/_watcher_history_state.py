"""Verify and rebind the retained history of an admitted Current watcher."""

import hashlib
import json

from FEATURE_PROGRAMMATIC.watcher_history.watcher_history import (
    _verified_history_file,
    _written_history_state,
)

from ...errors import WorkbenchUnavailableError


class _WatcherHistoryState:
    def note_mirror(self):
        """Fence saved deltas when another owner publication may mirror them."""
        self.mirror_generation += 1

    def _verified(self, *, expected=None):
        if self.uncertain:
            raise WorkbenchUnavailableError(
                "Watcher history admission is uncertain"
            )
        try:
            state, rows, digest = _verified_history_file(
                self.history,
                expected_state=self.verified_state
                if expected is None
                else expected,
            )
        except (OSError, ValueError, RuntimeError) as error:
            self.uncertain = True
            raise WorkbenchUnavailableError(
                "Watcher history unavailable"
            ) from error
        self.verified_state = state
        self.history._set_rows(rows)
        return state, rows, digest

    def verified_rows(self, *, prune=True):
        state, rows, _ = self._verified()
        if not prune:
            return rows
        try:
            retained, changed = self.history.prune()
            expected = _written_history_state(retained) if changed else state
            _, actual, _ = self._verified(expected=expected)
            if actual != retained:
                raise ValueError("Watcher history changed during retention")
        except (OSError, ValueError, RuntimeError) as error:
            self.uncertain = True
            raise WorkbenchUnavailableError(
                "Watcher history unavailable"
            ) from error
        return actual

    @staticmethod
    def _key(receipt):
        return json.dumps(receipt, sort_keys=True, separators=(",", ":"))

    @staticmethod
    def revision(rows):
        encoded = json.dumps(
            rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def rebind(self, receipt, selection):
        if self.uncertain:
            raise WorkbenchUnavailableError(
                "Watcher history admission is uncertain"
            )
        if not isinstance(receipt, dict):
            raise ValueError("Invalid watcher receipt")  # noqa: TRY004
        original = self.active
        if original is None or receipt not in (
            original["original_receipt"],
            original["receipt"],
        ):
            raise ValueError("Unknown watcher receipt")
        self._check_rebind_selection(selection)
        rows = self.verified_rows(prune=False)
        revision = self.revision(rows)
        if selection.manifest_sha256 == original["receipt"]["manifest_sha256"]:
            if (
                not original.get("rebind_snapshot")
                or revision == original["history_revision"]
            ):
                return original
            if original["mirror_generation"] == self.mirror_generation:
                raise WorkbenchUnavailableError(
                    "Watcher snapshot revision is stale"
                )
        if (
            original["sql_state"] != "uncommitted"
            or original.get("atom_commit") is not None
        ):
            raise WorkbenchUnavailableError(
                "Watcher outcome must be resolved before Manifest rebind"
            )
        identity = self._rebind_identity(
            receipt, selection, original, revision
        )
        if original["receipt"] == identity:
            self.selection = selection
            return original
        entry = {
            "receipt": identity,
            "original_receipt": original["original_receipt"],
            "rows": list(rows),
            "replace": True,
            "history_revision": revision,
            "sql_state": "uncommitted",
            "delivery_state": "active",
            "mirror_generation": self.mirror_generation,
            "rebind_snapshot": True,
        }
        self.active = entry
        self.selection = selection
        return entry

    def _rebind_identity(self, receipt, selection, original, revision):
        binding = {
            "original": original["original_receipt"],
            "manifest_sha256": selection.manifest_sha256,
            "history_revision": revision,
        }
        digest = hashlib.sha256(self._key(binding).encode("utf-8")).hexdigest()
        return {
            "instance_id": selection.instance_id,
            "manifest_sha256": selection.manifest_sha256,
            "owner_epoch": self.owner_epoch,
            "delivery_sequence": original["original_receipt"][
                "delivery_sequence"
            ],
            "batch_id": receipt["batch_id"],
            "payload_sha256": digest,
        }

    def _check_rebind_selection(self, selection):
        if (
            selection.root != self.selection.root
            or selection.control_root != self.selection.control_root
            or selection.control_relative != self.selection.control_relative
            or selection.instance_id != self.selection.instance_id
        ):
            raise ValueError("Watcher history ownership changed")
