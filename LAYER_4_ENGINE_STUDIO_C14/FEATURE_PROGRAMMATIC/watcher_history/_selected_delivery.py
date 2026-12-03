"""Track and verify selected watcher delivery and acknowledgement."""

import hashlib
import json
from uuid import UUID

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)

from ._records import _history_events
from ._retained_file import _written_history_state


def _append_selected_batch(history, batch, events, previous, control_relative):
    if not batch or not events:
        raise ValueError("Watcher batch evidence is unavailable")
    key = batch, json.dumps(events, sort_keys=True)
    if previous is not None and previous[0][0] == batch:
        if previous[0] != key:
            raise ValueError("Watcher batch identity changed")
        return previous
    admitted, crosses_control = _history_events(control_relative, events)
    retained, additions, replace = history.append_delta(admitted)
    mode, rows = ("snapshot", retained) if replace else ("delta", additions)
    return key, mode, rows, crosses_control


class _SelectedDelivery:
    def _delivery_identity(
        self, batch, events, owner_epoch, delivery_sequence
    ):
        if (
            not isinstance(self._launch_id, str)
            or str(UUID(self._launch_id)) != self._launch_id
            or UUID(self._launch_id).int == 0
            or owner_epoch != self._launch_id
            or type(delivery_sequence) is not int
            or delivery_sequence < 1
            or not isinstance(batch, str)
            or str(UUID(batch)) != batch
            or UUID(batch).int == 0
            or not isinstance(events, list)
        ):
            raise ValueError("Invalid watcher delivery identity")
        payload = json.dumps(
            events, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
        return {
            "instance_id": self._selection.instance_id,
            "manifest_sha256": self._selection.manifest_sha256,
            "owner_epoch": self._launch_id,
            "delivery_sequence": delivery_sequence,
            "batch_id": batch,
            "payload_sha256": hashlib.sha256(
                payload.encode("utf-8")
            ).hexdigest(),
        }

    @staticmethod
    def _delivery_status(entry):
        return {
            "delivery_receipt": entry["receipt"],
            "delivery_state": entry["delivery_state"],
            "sql_state": entry["sql_state"],
        }

    def _previous_delivery(self, identity, sequence):
        active = self._active
        if (
            active is None
            and self._tombstone is not None
            and sequence == self._last_sequence
        ):
            if self._tombstone["receipt"] != identity:
                raise ValueError("Watcher batch identity changed")
            return self._delivery_status(self._tombstone)
        if (
            active is not None
            and active["receipt"] == identity
            and (
                self._history_uncertain or active["sql_state"] != "uncommitted"
            )
        ):
            return self._delivery_status(active)
        return None

    def _require_next_delivery(self, identity, sequence):
        active = self._active
        if active is not None and active["receipt"] != identity:
            raise ValueError("Watcher delivery is unresolved")
        if active is not None and (
            active["history_state"] != self._verified_state
            and active["mirror_generation"] == self._mirror_generation
        ):
            raise ValueError("Watcher delivery history is stale")
        if active is None and (
            self._delivery_fenced or sequence != self._last_sequence + 1
        ):
            raise ValueError(
                "Watcher delivery sequence is stale or unavailable"
            )

    def _observe_batch(
        self, receipt, epoch, batch, events, owner_epoch, sequence
    ):
        identity = self._delivery_identity(
            batch, events, owner_epoch, sequence
        )
        previous = self._previous_delivery(identity, sequence)
        if previous is not None:
            return receipt | previous
        digest = self._prepare_history()
        self._require_next_delivery(identity, sequence)
        active = self._active
        prior = active["accepted"] if active is not None else None
        snapshot_retry = (
            active is not None
            and active["mirror_generation"] != self._mirror_generation
        )
        try:
            accepted = _append_selected_batch(
                self._history,
                batch,
                events,
                prior,
                self._selection.control_relative,
            )
        except OSError, RuntimeError:
            self._fence_history()
            raise
        _, mode, rows, crosses_control = accepted
        if (
            crosses_control
            and active is not None
            and epoch < active["crossing_epoch"]
        ):
            raise ValueError("Watcher crossing Atom epoch is stale")
        actual = self._verify_batch_write(prior, mode, rows, digest)
        watcher = self._accept_batch(
            identity, accepted, snapshot_retry, actual, epoch
        )
        return (
            receipt
            | {"watcher": watcher, "batch": batch}
            | self._delivery_status(self._active)
        )

    def _verify_batch_write(self, prior, mode, rows, digest):
        if prior is not None or (mode == "delta" and not rows):
            expected = self._verified_state
        elif mode == "snapshot":
            expected = _written_history_state(rows)
        else:
            expected = _written_history_state(
                rows,
                prefix=digest,
                prefix_length=self._verified_state["length"],
            )
        state, actual, _ = self._read_after_write(expected)
        if actual != self._history._cached_rows() or state != expected:
            self._fence_history()
            raise ValueError("Watcher history changed during admission")
        self._verified_state = state
        return actual

    def _accept_batch(self, identity, accepted, snapshot_retry, actual, epoch):
        key, mode, rows, crosses_control = accepted
        if self._active is None:
            self._active = {
                "receipt": identity,
                "accepted": accepted,
                "sql_state": "uncommitted",
                "delivery_state": "active",
                "history_state": self._verified_state,
                "mirror_generation": self._mirror_generation,
            }
        elif snapshot_retry:
            self._active["accepted"] = (
                key,
                "snapshot",
                actual,
                crosses_control,
            )
            self._active["history_state"] = self._verified_state
            self._active["mirror_generation"] = self._mirror_generation
            mode, rows = "snapshot", actual
        if crosses_control:
            self._active["crossing_epoch"] = epoch
            mode, rows = "snapshot", actual
        return mode, rows

    def mark_sql_state(self, delivery_receipt, state):
        if self._active is None or self._active["receipt"] != delivery_receipt:
            raise ValueError("Unknown watcher receipt")
        if state not in {"committed", "unknown"}:
            raise ValueError("Invalid watcher SQL state")
        if self._active["sql_state"] == "committed" and state != "committed":
            raise ValueError("Watcher SQL state cannot regress")
        if state == "committed":
            try:
                self._verify_state()
            except (OSError, ValueError, RuntimeError) as error:
                raise WorkbenchUnavailableError(
                    "Watcher history unavailable"
                ) from error
        self._active["sql_state"] = state

    def ack(self, delivery_receipt, disposition):
        if disposition not in {"completed", "fenced"}:
            raise ValueError("Invalid watcher acknowledgement")
        if self._active is None:
            if (
                self._tombstone is not None
                and self._tombstone["receipt"] == delivery_receipt
                and self._tombstone["delivery_state"] == disposition
            ):
                return {
                    "receipt": delivery_receipt,
                    "disposition": disposition,
                }
            raise ValueError("Unknown watcher acknowledgement")
        if self._active["receipt"] != delivery_receipt:
            raise ValueError("Unknown watcher receipt")
        if disposition == "completed":
            if self._active["sql_state"] != "committed":
                raise ValueError("Watcher SQL commit is not confirmed")
            try:
                self._verify_state()
            except (OSError, ValueError, RuntimeError) as error:
                raise WorkbenchUnavailableError(
                    "Watcher history unavailable"
                ) from error
        self._last_sequence = delivery_receipt["delivery_sequence"]
        self._tombstone = {
            "receipt": self._active["receipt"],
            "sql_state": self._active["sql_state"],
            "delivery_state": disposition,
        }
        self._active = None
        self._delivery_fenced = disposition == "fenced"
        return {"receipt": delivery_receipt, "disposition": disposition}
