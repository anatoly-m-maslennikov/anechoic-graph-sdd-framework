"""Current watcher delivery, SQL mirror and Atom receipt ownership."""

from __future__ import annotations

import hashlib
import json
import sys
from typing import Any
from uuid import UUID

from FEATURE_PROGRAMMATIC.watcher_history.watcher_history import (
    WatcherChangeLog as _RetainedHistory,
    _history_events,
    _verified_history_file,
    _written_history_state,
    validate_change_record,
)

from ...errors import WorkbenchUnavailableError


class WatcherChangeLog(_RetainedHistory):
    """Use the shared retained file with the Current receipt and SQL owner."""

    def batch_owner(self, selection, owner_epoch=None):
        return WatcherBatchOwner(selection, self, owner_epoch)

    @staticmethod
    def mirror_rows(connection, rows, *, replace, in_transaction=False):
        mirror_change_rows(
            connection, rows, replace=replace, in_transaction=in_transaction
        )


class WatcherBatchOwner:
    """Bind a live Runtime's watcher receipts to one durable history owner."""

    def __init__(self, selection, history, owner_epoch=None):
        self.selection = selection
        self.history = history
        if owner_epoch is not None and (
            not isinstance(owner_epoch, str)
            or str(UUID(owner_epoch)) != owner_epoch
            or UUID(owner_epoch).int == 0
        ):
            raise ValueError("Invalid watcher owner epoch")
        self.owner_epoch = owner_epoch
        self.active = None
        self.tombstone = None
        self.last_sequence = 0
        self.fenced = False
        self.uncertain = False
        self.verified_state = None
        self.mirror_generation = 0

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

    def _delivery(self, request):
        if self.uncertain:
            raise WorkbenchUnavailableError(
                "Watcher history admission is uncertain"
            )
        if not isinstance(request, dict) or set(request) != {
            "instance_id",
            "manifest_sha256",
            "owner_epoch",
            "delivery_sequence",
            "batch_id",
            "events",
        }:
            raise ValueError("Invalid watcher batch")
        if (
            request["instance_id"] != self.selection.instance_id
            or self.owner_epoch is None
            or request["owner_epoch"] != self.owner_epoch
        ):
            raise ValueError("Foreign watcher batch")
        sequence = request["delivery_sequence"]
        if type(sequence) is not int or sequence < 1:
            raise ValueError("Invalid watcher delivery sequence")
        batch = request["batch_id"]
        if (
            not isinstance(batch, str)
            or str(UUID(batch)) != batch
            or UUID(batch).int == 0
        ):
            raise ValueError("Invalid watcher batch identity")
        events = request["events"]
        admitted, _ = _history_events(self.selection.control_relative, events)
        payload = json.dumps(
            events, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
        digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        identity = {
            "instance_id": request["instance_id"],
            "manifest_sha256": request["manifest_sha256"],
            "owner_epoch": self.owner_epoch,
            "delivery_sequence": sequence,
            "batch_id": batch,
            "payload_sha256": digest,
        }
        return identity, admitted

    def admit(self, request):
        identity, admitted = self._delivery(request)
        sequence = identity["delivery_sequence"]
        if self.active is not None:
            entry = self.active
            if entry["original_receipt"] != identity:
                raise ValueError("Watcher batch identity changed")
            self._verified()
            return entry
        if self.tombstone is not None and sequence == self.last_sequence:
            if self.tombstone["original_receipt"] != identity:
                raise ValueError("Watcher batch identity changed")
            return self.tombstone
        if request["manifest_sha256"] != self.selection.manifest_sha256:
            raise ValueError("Foreign watcher batch")
        if self.fenced or sequence != self.last_sequence + 1:
            raise ValueError(
                "Watcher delivery sequence is stale or unavailable"
            )
        return self._append_delivery(identity, admitted)

    def _append_delivery(self, identity, admitted):
        state, _, prefix = self._verified()
        try:
            retained, additions, replace = self.history.append_delta(admitted)
            if replace:
                expected = _written_history_state(retained)
            elif additions:
                expected = _written_history_state(
                    additions, prefix=prefix, prefix_length=state["length"]
                )
            else:
                expected = state
            _, actual, _ = self._verified(expected=expected)
            if actual != retained:
                raise ValueError("Watcher history changed during admission")
        except (OSError, ValueError, RuntimeError) as error:
            self.uncertain = True
            raise WorkbenchUnavailableError(
                "Watcher history admission is uncertain"
            ) from error
        entry = {
            "receipt": identity,
            "original_receipt": identity,
            "rows": retained if replace else additions,
            "replace": replace,
            "sql_state": "uncommitted",
            "delivery_state": "active",
            "mirror_generation": self.mirror_generation,
        }
        if replace:
            entry["history_revision"] = self.revision(retained)
        self.active = entry
        return entry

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
        if (
            selection.root != self.selection.root
            or selection.control_root != self.selection.control_root
            or selection.control_relative != self.selection.control_relative
            or selection.instance_id != self.selection.instance_id
        ):
            raise ValueError("Watcher history ownership changed")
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
        binding = {
            "original": original["original_receipt"],
            "manifest_sha256": selection.manifest_sha256,
            "history_revision": revision,
        }
        digest = hashlib.sha256(self._key(binding).encode("utf-8")).hexdigest()
        identity = {
            "instance_id": selection.instance_id,
            "manifest_sha256": selection.manifest_sha256,
            "owner_epoch": self.owner_epoch,
            "delivery_sequence": original["original_receipt"][
                "delivery_sequence"
            ],
            "batch_id": receipt["batch_id"],
            "payload_sha256": digest,
        }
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

    def lookup(self, receipt):
        if not isinstance(receipt, dict):
            raise ValueError("Invalid watcher receipt")  # noqa: TRY004
        entry = self.active
        if entry is None or entry["receipt"] != receipt:
            raise ValueError("Foreign or stale watcher receipt")
        if (
            receipt["instance_id"] != self.selection.instance_id
            or receipt["manifest_sha256"] != self.selection.manifest_sha256
        ):
            raise ValueError("Foreign or stale watcher receipt")
        return entry

    def acknowledge(self, receipt, disposition):
        if disposition not in {"completed", "fenced"}:
            raise ValueError("Invalid watcher acknowledgement")
        if self.active is None:
            if (
                self.tombstone is not None
                and self.tombstone["receipt"] == receipt
                and self.tombstone["delivery_state"] == disposition
            ):
                return {"receipt": receipt, "disposition": disposition}
            raise ValueError("Unknown watcher acknowledgement")
        entry = self.lookup(receipt)
        if disposition == "completed" and entry["sql_state"] != "committed":
            raise ValueError("Watcher SQL commit is not confirmed")
        if disposition == "completed":
            self.verified_rows(prune=False)
        self.last_sequence = receipt["delivery_sequence"]
        self.tombstone = {
            "receipt": entry["receipt"],
            "original_receipt": entry["original_receipt"],
            "sql_state": entry["sql_state"],
            "delivery_state": disposition,
        }
        self.active = None
        self.fenced = disposition == "fenced"
        return {"receipt": receipt, "disposition": disposition}


def mirror_change_log(
    connection: Any,
    log: WatcherChangeLog,
    events: list[dict[str, str | None]] | None = None,
    *,
    initialize: bool = False,
    in_transaction: bool = False,
) -> None:
    "Mirror the file owner's delta while the caller holds its database lock."
    if events is not None:
        rows, additions, replace = log.append_delta(events)
        replace = replace or initialize
        rows = rows if replace else additions
    else:
        rows, changed = log.prune()
        if not changed and not initialize:
            return
        replace = True
    mirror_change_rows(
        connection, rows, replace=replace, in_transaction=in_transaction
    )


def mirror_change_rows(connection, rows, *, replace, in_transaction=False):
    """Mirror an already persisted receipt; never append it to history again."""
    retained = [validate_change_record(row) for row in rows]
    if not retained and not replace:
        return
    try:
        if not in_transaction:
            connection.execute("BEGIN TRANSACTION")
        if replace:
            connection.execute("DELETE FROM ops.change_log")
        if retained:
            connection.execute(
                "INSERT INTO ops.change_log "
                "SELECT json_extract_string(value, '$.observed_at')"
                "::TIMESTAMPTZ, "
                "json_extract_string(value, '$.operation'), "
                "json_extract_string(value, '$.old_path'), "
                "json_extract_string(value, '$.new_path') FROM json_each(?::JSON)",
                [json.dumps(retained, separators=(",", ":"))],
            )
        if not in_transaction:
            connection.execute("COMMIT")
    except Exception as error:
        print(
            f"query store change-log refresh failed: {error}", file=sys.stderr
        )
        raise WorkbenchUnavailableError(
            "query store unavailable; Workbench restart required"
        ) from error
