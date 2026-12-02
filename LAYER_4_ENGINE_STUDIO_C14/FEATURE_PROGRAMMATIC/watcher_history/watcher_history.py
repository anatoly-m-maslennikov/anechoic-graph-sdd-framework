"""Guarded watcher history and selected continuity for one Project."""

from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import json
import os
import secrets
import stat
import threading
from pathlib import Path, PurePosixPath
from uuid import UUID

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    settings.project.project__shared import (
    console_state_path,
)  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__pub import (
    CEILINGS,
    ReadContext,
    open_regular,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.manifest_pin__pub import (
    check_native_manifest,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    PROJECT_SELECTION,
    WorkbenchUnavailableError,
)

_OPERATIONS = {"create", "update", "rename", "move", "remove"}


class _ContinuityAuthority:
    """One in-memory witness authority for one live Project coordinator."""

    def __init__(self, selection, history):
        self.scope = (
            selection.instance_id,
            str(selection.root),
            str(selection.control_relative),
            str(history._path),
        )
        self.lock = threading.RLock()
        self.generation = 0
        self.secret = secrets.token_bytes(32)
        self.pending = None
        self.closed = False
        self.blocked = False

    def mac(self, payload):
        content = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hmac.new(
            self.secret, content.encode("utf-8"), "sha256"
        ).hexdigest()

    def check(self, witness):
        if (
            self.closed
            or self.blocked
            or self.pending is None
            or witness != self.pending
            or witness["payload"].get("authority_generation")
            != self.generation
            or not hmac.compare_digest(
                witness["mac"], self.mac(witness["payload"])
            )
        ):
            raise ValueError("Watcher continuity authority is unavailable")

    def close(self):
        with self.lock:
            self.closed = True
            self.pending = None
            self.secret = b""

    def status(self):
        with self.lock:
            if self.closed:
                return {"state": "closed"}
            if self.blocked:
                return {"state": "fenced"}
            return {
                "state": "pending" if self.pending is not None else "ready"
            }


def _path_value(value: object, field: str, *, required: bool) -> str | None:
    if value is None and not required:
        return None
    if not isinstance(value, str) or not value:
        raise ValueError(
            f"{field} must be a non-empty string"
            if required
            else f"{field} must be a string or null"
        )
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError(f"{field} must be valid UTF-8") from error
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"{field} must be repository-relative")
    return value


def validate_change_record(value: object) -> dict[str, str | None]:
    """Validate the one four-field record shape shared by file and DuckDB."""
    fields = {"observed_at", "operation", "old_path", "new_path"}
    if not isinstance(value, dict) or set(value) != fields:
        raise ValueError("watcher change log is unavailable")
    observed_at, operation = value["observed_at"], value["operation"]
    if (
        not isinstance(observed_at, str)
        or not isinstance(operation, str)
        or operation not in _OPERATIONS
    ):
        raise ValueError("watcher change log is unavailable")
    try:
        timestamp = dt.datetime.fromisoformat(observed_at)
    except ValueError as error:
        raise ValueError("watcher change log is unavailable") from error
    if timestamp.tzinfo is None:
        raise ValueError("watcher change log is unavailable")
    old_path = _path_value(
        value["old_path"],
        "old_path",
        required=operation in {"remove", "rename", "move"},
    )
    new_path = _path_value(
        value["new_path"],
        "new_path",
        required=operation in {"create", "update", "rename", "move"},
    )
    if (operation in {"create", "update"} and old_path is not None) or (
        operation == "remove" and new_path is not None
    ):
        raise ValueError("watcher change log is unavailable")
    return {
        "observed_at": observed_at,
        "operation": operation,
        "old_path": old_path,
        "new_path": new_path,
    }


class WatcherChangeLog:
    "Own the runtime NDJSON file; QueryStore mirrors returned retained rows."

    TTL = dt.timedelta(hours=48)
    MAX_ROWS = 100_000

    def __init__(self, root: Path) -> None:
        self._path = (
            console_state_path(Path(root)) / "watcher-change-log.ndjson"
        )
        self._rows: list[dict[str, str | None]] | None = None
        self._next_expiry: dt.datetime | None = None

    @staticmethod
    def _now() -> dt.datetime:
        return dt.datetime.now(dt.UTC)

    def _read(self) -> list[dict[str, str | None]]:
        try:
            lines = self._path.read_text(encoding="utf-8").splitlines()
        except FileNotFoundError:
            return []
        except (OSError, UnicodeError) as error:
            raise ValueError("watcher change log is unavailable") from error
        try:
            return [
                validate_change_record(json.loads(line))
                for line in lines
                if line
            ]
        except json.JSONDecodeError as error:
            raise ValueError("watcher change log is unavailable") from error

    def _write(self, rows: list[dict[str, str | None]]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self._path.with_suffix(".tmp")
        content = "".join(
            json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
            for row in rows
        )
        temporary.write_text(content, encoding="utf-8")
        temporary.replace(self._path)

    def _append(self, rows: list[dict[str, str | None]]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("a", encoding="utf-8") as handle:
            for row in rows:
                handle.write(
                    json.dumps(row, ensure_ascii=False, separators=(",", ":"))
                    + "\n"
                )

    def _set_rows(self, rows: list[dict[str, str | None]]) -> None:
        self._rows = rows
        self._next_expiry = min(
            (
                dt.datetime.fromisoformat(str(row["observed_at"])) + self.TTL
                for row in rows
            ),
            default=None,
        )

    def _cached_rows(self) -> list[dict[str, str | None]]:
        if self._rows is None:
            self._set_rows(self._read())
        assert self._rows is not None
        return self._rows

    @classmethod
    def _retain(
        cls, rows: list[dict[str, str | None]], now: dt.datetime
    ) -> list[dict[str, str | None]]:
        cutoff = now - cls.TTL
        dated: list[tuple[dt.datetime, int, dict[str, str | None]]] = []
        for index, row in enumerate(rows):
            timestamp = dt.datetime.fromisoformat(str(row["observed_at"]))
            if timestamp >= cutoff:
                dated.append((timestamp, index, row))
        if len(dated) > cls.MAX_ROWS:
            retained_indexes = {
                index for _at, index, _row in sorted(dated)[: -cls.MAX_ROWS]
            }
            dated = [item for item in dated if item[1] not in retained_indexes]
        return [row for _at, _index, row in dated]

    def append_delta(
        self,
        events: object,
        *,
        atomic=False,
    ) -> tuple[list[dict[str, str | None]], list[dict[str, str | None]], bool]:
        "Append a batch, reporting whether retention required a full replacement."
        if not isinstance(events, list):
            raise ValueError("watcher events must be a list")
        now = self._now()
        original = self._cached_rows()
        before = original
        replace_required = False
        if self._next_expiry is not None and now >= self._next_expiry:
            before = self._retain(before, now)
            replace_required = before != original
        observed_at = now.isoformat()
        additions: list[dict[str, str | None]] = []
        for event in events:
            if (
                not isinstance(event, dict)
                or set(event) - {"operation", "old_path", "new_path"}
                or "operation" not in event
            ):
                raise ValueError("watcher event is invalid")
            additions.append(
                validate_change_record(
                    {
                        "observed_at": observed_at,
                        "operation": event["operation"],
                        "old_path": event.get("old_path"),
                        "new_path": event.get("new_path"),
                    }
                )
            )
        retained = self._retain(before + additions, now)
        replace_required = replace_required or retained != before + additions
        if replace_required or (atomic and additions):
            self._write(retained)
        elif additions:
            self._append(additions)
        self._set_rows(retained)
        return retained, additions, replace_required

    def append(
        self, events: object
    ) -> tuple[list[dict[str, str | None]], bool]:
        rows, additions, replace_required = self.append_delta(events)
        return rows, bool(additions) or replace_required

    def prune(self) -> tuple[list[dict[str, str | None]], bool]:
        before = self._cached_rows()
        now = self._now()
        if self._next_expiry is None or now < self._next_expiry:
            return before, False
        retained = self._retain(before, now)
        changed = retained != before
        if changed:
            self._write(retained)
        self._set_rows(retained)
        return retained, changed


def _history_events(control_relative, events):
    """Validate both endpoints before filtering to the control root."""
    """Project changes into the control root and report a crossing move."""
    if not isinstance(events, list):
        raise ValueError("watcher events must be a list")  # noqa: TRY004
    control = PurePosixPath(control_relative)
    result = []
    crosses_control = False
    for event in events:
        if not isinstance(event, dict) or set(event) != {
            "operation",
            "old_path",
            "new_path",
        }:
            raise ValueError("watcher event is invalid")
        row = validate_change_record(
            {"observed_at": "2000-01-01T00:00:00+00:00", **event}
        )
        old, new = row["old_path"], row["new_path"]
        old_in = old is not None and PurePosixPath(old).is_relative_to(control)
        new_in = new is not None and PurePosixPath(new).is_relative_to(control)
        if not old_in and not new_in:
            continue
        operation = row["operation"]
        if operation in {"move", "rename"}:
            crosses_control |= old_in != new_in
            if not old_in:
                operation, old = "create", None
            elif not new_in:
                operation, new = "remove", None
            else:
                operation = (
                    "rename"
                    if PurePosixPath(old).parent == PurePosixPath(new).parent
                    else "move"
                )
        result.append(
            {"operation": operation, "old_path": old, "new_path": new}
        )
    return result, crosses_control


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


def _read_history_digest(stream, size):
    digest = hashlib.sha256()
    length = 0
    remaining = size
    while remaining:
        chunk = stream.read(min(remaining, 1024 * 1024))
        if not chunk:
            raise ValueError("Watcher history changed during read")
        remaining -= len(chunk)
        digest.update(chunk)
        length += len(chunk)
    return length, digest


def _read_history_rows(stream, size):
    stream.seek(0)
    rows = []
    remaining = size
    while remaining:
        line = stream.readline(remaining)
        if not line:
            raise ValueError("Watcher history changed during read")
        remaining -= len(line)
        if line.rstrip(b"\r\n"):
            rows.append(
                validate_change_record(json.loads(line.decode("utf-8")))
            )
    return rows


def _file_version(info):
    return (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )


def _verified_history_file(history, *, expected_state=None):
    """Read and validate one exact canonical file state for handoff."""
    if history._path.resolve() != history._path:
        raise ValueError("Watcher history path differs from its Project")
    try:
        descriptor = open_regular(history._path)
    except FileNotFoundError:
        state = {"present": False, "length": 0, "sha256": None}
        if expected_state is not None and state != expected_state:
            raise ValueError("Watcher history presence changed")
        return state, [], hashlib.sha256()
    try:
        with os.fdopen(descriptor, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode):
                raise ValueError("Watcher history is not a regular file")
            if expected_state is not None and (
                not expected_state["present"]
                or before.st_size != expected_state["length"]
            ):
                raise ValueError("Watcher history size or presence changed")
            length, digest = _read_history_digest(stream, before.st_size)
            if (
                expected_state is not None
                and digest.hexdigest() != expected_state["sha256"]
            ):
                raise ValueError("Watcher history content changed")
            rows = _read_history_rows(stream, before.st_size)
            after = os.fstat(stream.fileno())
        current = history._path.lstat()
        if (
            length != before.st_size
            or _file_version(before) != _file_version(after)
            or _file_version(after) != _file_version(current)
        ):
            raise ValueError("Watcher history changed during read")
    except (UnicodeError, json.JSONDecodeError) as error:
        raise ValueError("Watcher history unavailable") from error
    state = {"present": True, "length": length, "sha256": digest.hexdigest()}
    if expected_state is not None and state != expected_state:
        raise ValueError("Watcher history content changed")
    return state, rows, digest


def _written_history_state(rows, *, prefix=None, prefix_length=0):
    digest = prefix.copy() if prefix is not None else hashlib.sha256()
    length = prefix_length
    for row in rows:
        raw = (
            json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
        ).encode("utf-8")
        digest.update(raw)
        length += len(raw)
    return {"present": True, "length": length, "sha256": digest.hexdigest()}


def _successor_binding(selection, catalog_generation, model_pin):
    if (
        selection.structure_snapshot is None
        or not isinstance(model_pin, (tuple, list))
        or len(model_pin) != 3
        or not all(isinstance(part, str) and part for part in model_pin)
        or selection.root.resolve() != selection.root
    ):
        raise ValueError("Watcher successor binding is unavailable")
    reader = ReadContext(roots=[str(selection.root)], limits=dict(CEILINGS))
    check_native_manifest(reader, selection, None)
    root = selection.root.stat()
    descriptor = open_regular(selection.structure_snapshot)
    digest = hashlib.sha256()
    with os.fdopen(descriptor, "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("Watcher Structure is unavailable")
        remaining = before.st_size
        while remaining:
            chunk = stream.read(min(remaining, 1024 * 1024))
            if not chunk:
                raise ValueError("Watcher Structure changed during binding")
            digest.update(chunk)
            remaining -= len(chunk)
        after = os.fstat(stream.fileno())
    current = selection.structure_snapshot.lstat()
    if (
        before.st_dev,
        before.st_ino,
        before.st_size,
        before.st_mtime_ns,
        before.st_ctime_ns,
    ) != (
        after.st_dev,
        after.st_ino,
        after.st_size,
        after.st_mtime_ns,
        after.st_ctime_ns,
    ) or (
        after.st_dev,
        after.st_ino,
        after.st_size,
        after.st_mtime_ns,
        after.st_ctime_ns,
    ) != (
        current.st_dev,
        current.st_ino,
        current.st_size,
        current.st_mtime_ns,
        current.st_ctime_ns,
    ):
        raise ValueError("Watcher Structure changed during binding")
    normalized = PROJECT_SELECTION.dump_python(selection, mode="json")
    normalized["structure_snapshot"] = None
    encoded = json.dumps(
        normalized,
        sort_keys=True,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).encode("utf-8")
    return {
        "selection_sha256": hashlib.sha256(encoded).hexdigest(),
        "manifest_sha256": selection.manifest_sha256,
        "model_fingerprint": model_pin[1],
        "model_descriptor_sha256": model_pin[2],
        "structure_sha256": digest.hexdigest(),
        "catalog_generation": catalog_generation,
        "root_device": root.st_dev,
        "root_inode": root.st_ino,
    }


def selected_observation_owner(
    selection,
    catalog_generation,
    *,
    launch_id=None,
    model_pin=None,
    continuation=None,
    continuity_authority=None,
):
    """Bind selected observation delivery to the admitted C45 Project."""
    return _SelectedObservationOwner(
        selection,
        catalog_generation,
        launch_id,
        model_pin,
        continuation,
        continuity_authority,
    )


class _SelectedObservationOwner:
    def __init__(
        self,
        selection,
        catalog_generation,
        launch_id,
        model_pin,
        continuation,
        continuity_authority,
    ):
        self._selection = selection
        self._catalog_generation = catalog_generation
        self._launch_id = launch_id
        self._continuation = continuation
        self._history = WatcherChangeLog(selection.root)
        self._active = None
        self._tombstone = None
        self._last_sequence = 0
        self._delivery_fenced = False
        self._mirror_generation = 0
        self._history_uncertain = False
        self._sealed = False
        self._pending_snapshot = None
        try:
            self._authority = self._admit_authority(continuity_authority)
            if continuation is None:
                self._verified_state, initial_rows, _ = _verified_history_file(
                    self._history
                )
            else:
                self._verified_state, initial_rows, self._pending_snapshot = (
                    self._admit_continuation(model_pin)
                )
            self._history._set_rows(initial_rows)
        except (OSError, ValueError, TypeError, KeyError) as error:
            raise WorkbenchUnavailableError(
                "Watcher history unavailable"
            ) from error
        self.continuity_handle = self._authority
        self.close_continuity = self._authority.close
        self.continuity_status = self._authority.status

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

    def __call__(
        self,
        instance,
        catalog,
        epoch,
        target,
        *,
        batch=None,
        events=None,
        owner_epoch=None,
        delivery_sequence=None,
    ):
        """Read owned facts and attest the reviewed empty Current observations."""
        if (
            instance != self._selection.instance_id
            or catalog != self._catalog_generation
            or type(epoch) is not int
            or epoch < 0
            or (epoch == 0) != (target == "startup")
            or target
            not in {
                "startup",
                "all",
                "change_log",
                "live_runs",
                "runtime_diagnostics",
                "watcher_batch",
            }
        ):
            raise WorkbenchUnavailableError(
                "Foreign or stale observation basis"
            )
        receipt = {"basis": (instance, catalog, epoch, target)}
        try:
            if self._pending_snapshot is not None:
                return receipt | {"watcher": self._pending_watcher(target)}
            if self._sealed:
                raise ValueError("Watcher history is fenced")
            if target == "watcher_batch":
                return self._observe_batch(
                    receipt,
                    epoch,
                    batch,
                    events,
                    owner_epoch,
                    delivery_sequence,
                )
            if target in {"startup", "all", "change_log"}:
                receipt["watcher"] = self._observe_snapshot(target)
        except (OSError, ValueError, RuntimeError) as error:
            raise WorkbenchUnavailableError(
                "Watcher history unavailable"
            ) from error

        for role in ("live_runs", "runtime_diagnostics"):
            if target in {"all", role}:
                receipt[role] = ()
        return receipt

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

    def _prepare_history(self):
        if self._history_uncertain:
            raise ValueError("Watcher history is fenced")
        rows, digest = self._verify_state()
        self._history._set_rows(rows)
        if self._history._path.resolve() != self._history._path:
            raise ValueError("Watcher history path differs from its Project")
        return digest

    def _observe_snapshot(self, target):
        self._prepare_history()
        if target in {"all", "change_log"}:
            self._mirror_generation += 1
        try:
            rows, changed = self._history.prune()
        except OSError, ValueError, RuntimeError:
            self._fence_history()
            raise
        expected = (
            _written_history_state(rows) if changed else self._verified_state
        )
        state, actual, _ = self._read_after_write(expected)
        if actual != rows or state != expected:
            self._fence_history()
            raise ValueError("Watcher history changed during retention")
        self._verified_state = state
        return "snapshot", rows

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
