"""Bind watcher history to one in-memory continuity authority."""

import secrets

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)

from ._continuity_binding import _ContinuityAuthority, _successor_binding
from ._retained_file import _verified_history_file, _written_history_state


class _SelectedContinuity:
    def _admit_authority(self, authority):
        selection = self._selection
        if self._continuation is None:
            if authority is not None:
                raise ValueError("Unexpected watcher continuity authority")
            return _ContinuityAuthority(selection, self._history)
        if not isinstance(
            authority, _ContinuityAuthority
        ) or authority.scope != (
            selection.instance_id,
            str(selection.root),
            str(selection.control_relative),
            str(self._history._path),
        ):
            raise ValueError("Watcher continuity authority differs")
        return authority

    def _admit_continuation(self, model_pin):
        selection = self._selection
        continuation = self._continuation
        authority = self._authority
        if not isinstance(self._launch_id, str) or not self._launch_id:
            raise ValueError("Watcher successor launch is unavailable")
        if not isinstance(continuation, dict) or set(continuation) != {
            "handoff_id",
            "predecessor_catalog",
            "predecessor_launch_id",
            "successor",
            "witness",
        }:
            raise ValueError("Invalid watcher continuation")
        witness = continuation["witness"]
        with authority.lock:
            if (
                not isinstance(witness, dict)
                or set(witness) != {"payload", "mac"}
                or not isinstance(witness["payload"], dict)
                or not isinstance(witness["mac"], str)
            ):
                raise ValueError("Watcher continuity witness differs")
            authority.check(witness)
            actual_successor = _successor_binding(
                selection, self._catalog_generation, model_pin
            )
            if continuation["successor"] != actual_successor:
                raise ValueError("Watcher successor binding differs")
            try:
                state, initial_rows, _ = _verified_history_file(
                    self._history, expected_state=witness["payload"]["state"]
                )
            except OSError, ValueError, RuntimeError:
                authority.blocked = True
                raise
            expected = {
                "version": 1,
                "authority_generation": authority.generation,
                "instance_id": selection.instance_id,
                "root": str(selection.root),
                "control": str(selection.control_relative),
                "history": str(self._history._path),
                "predecessor_catalog": continuation["predecessor_catalog"],
                "predecessor_launch_id": continuation["predecessor_launch_id"],
                "successor": actual_successor,
                "handoff_id": continuation["handoff_id"],
                "state": state,
            }
            if witness["payload"] != expected:
                raise ValueError("Watcher continuity witness differs")
            pending = self._history._retain(initial_rows, self._history._now())
            return state, initial_rows, pending

    def _fence_history(self):
        with self._authority.lock:
            self._history_uncertain = True
            self._authority.blocked = True

    def _verify_state(self):
        try:
            state, rows, digest = _verified_history_file(
                self._history, expected_state=self._verified_state
            )
        except OSError, ValueError, RuntimeError:
            self._fence_history()
            raise
        if state != self._verified_state:
            self._fence_history()
            raise ValueError("Watcher history changed outside its owner")
        return rows, digest

    def _read_after_write(self, expected_state):
        try:
            return _verified_history_file(
                self._history, expected_state=expected_state
            )
        except OSError, ValueError, RuntimeError:
            self._fence_history()
            raise

    def seal_continuation(self, handoff_id, successor):
        if (
            self._sealed
            or self._pending_snapshot is not None
            or self._history_uncertain
            or self._active is not None
            or not isinstance(self._launch_id, str)
            or not self._launch_id
            or len(self._launch_id) > 128
        ):
            raise WorkbenchUnavailableError("Watcher history cannot be sealed")
        if (
            not isinstance(handoff_id, str)
            or not handoff_id
            or len(handoff_id) > 128
            or not isinstance(successor, dict)
            or set(successor)
            != {
                "selection_sha256",
                "manifest_sha256",
                "model_fingerprint",
                "model_descriptor_sha256",
                "structure_sha256",
                "catalog_generation",
                "root_device",
                "root_inode",
            }
            or any(
                not isinstance(successor[key], str)
                or not successor[key]
                or len(successor[key]) > 128
                for key in (
                    "selection_sha256",
                    "manifest_sha256",
                    "model_fingerprint",
                    "model_descriptor_sha256",
                    "structure_sha256",
                    "catalog_generation",
                )
            )
            or type(successor["root_device"]) is not int
            or type(successor["root_inode"]) is not int
        ):
            raise ValueError("Invalid watcher handoff binding")
        with self._authority.lock:
            try:
                if (
                    self._authority.closed
                    or self._authority.blocked
                    or self._authority.pending is not None
                ):
                    raise ValueError(
                        "Watcher continuity authority is unavailable"
                    )
                self._verify_state()
                root = self._selection.root.stat()
                if (successor["root_device"], successor["root_inode"]) != (
                    root.st_dev,
                    root.st_ino,
                ):
                    raise ValueError("Watcher successor root changed")
                payload = {
                    "version": 1,
                    "authority_generation": self._authority.generation,
                    "instance_id": self._selection.instance_id,
                    "root": str(self._selection.root),
                    "control": str(self._selection.control_relative),
                    "history": str(self._history._path),
                    "predecessor_catalog": self._catalog_generation,
                    "predecessor_launch_id": self._launch_id,
                    "successor": successor,
                    "handoff_id": handoff_id,
                    "state": self._verified_state,
                }
                witness = {
                    "payload": payload,
                    "mac": self._authority.mac(payload),
                }
                self._authority.pending = witness
            except (OSError, ValueError) as error:
                if self._history_uncertain or isinstance(error, OSError):
                    self._authority.blocked = True
                raise WorkbenchUnavailableError(
                    "Watcher history unavailable"
                ) from error
            self._sealed = True
            return witness

    def confirm_continuation(self):
        with self._authority.lock:
            if self._pending_snapshot is None:
                raise WorkbenchUnavailableError(
                    "Watcher continuation is unavailable"
                )
            try:
                self._authority.check(self._continuation["witness"])
            except (KeyError, TypeError, ValueError) as error:
                raise WorkbenchUnavailableError(
                    "Watcher continuation is unavailable"
                ) from error
            try:
                if self._history_uncertain:
                    raise ValueError("Watcher history is uncertain")
                original, _ = self._verify_state()
                if original != self._pending_snapshot:
                    self._history._write(self._pending_snapshot)
                self._history._set_rows(self._pending_snapshot)
                expected = (
                    _written_history_state(self._pending_snapshot)
                    if original != self._pending_snapshot
                    else self._verified_state
                )
                state, rows, _ = _verified_history_file(
                    self._history, expected_state=expected
                )
                if rows != self._pending_snapshot or state != expected:
                    raise ValueError(
                        "Watcher history changed during confirmation"
                    )
                self._verified_state = state
                self._authority.generation += 1
                self._authority.secret = secrets.token_bytes(32)
                self._authority.pending = None
                self._pending_snapshot = None
            except (OSError, ValueError, RuntimeError) as error:
                self._history_uncertain = True
                self._authority.blocked = True
                raise WorkbenchUnavailableError(
                    "Watcher history unavailable"
                ) from error

    def _pending_watcher(self, target):
        with self._authority.lock:
            self._authority.check(self._continuation["witness"])
            if target != "startup":
                raise ValueError("Watcher continuation is pending")
            try:
                self._verify_state()
            except OSError, ValueError, RuntimeError:
                self._authority.blocked = True
                raise
            return "snapshot", list(self._pending_snapshot)
