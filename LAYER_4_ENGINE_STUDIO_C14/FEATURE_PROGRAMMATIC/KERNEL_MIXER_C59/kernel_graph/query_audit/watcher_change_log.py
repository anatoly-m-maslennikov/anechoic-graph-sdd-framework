"""Bounded durable watcher observations for one Workbench Project."""

from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import json
import os
import secrets
import stat
import sys
import threading
from pathlib import Path, PurePosixPath
from typing import Any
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
)

from ...errors import WorkbenchUnavailableError

_OPERATIONS = {"create", "update", "rename", "move", "remove"}
class _ContinuityAuthority:
    """One in-memory witness authority for one live Project coordinator."""

    def __init__(self, selection, history):
        self.scope = (
            selection.instance_id, str(selection.root),
            str(selection.control_relative), str(history._path),
        )
        self.lock = threading.RLock()
        self.generation = 0
        self.secret = secrets.token_bytes(32)
        self.pending = None
        self.closed = False
        self.blocked = False

    def mac(self, payload):
        content = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hmac.new(self.secret, content.encode("utf-8"), "sha256").hexdigest()

    def check(self, witness):
        if (
            self.closed or self.blocked or self.pending is None
            or witness != self.pending
            or witness["payload"].get("authority_generation") != self.generation
            or not hmac.compare_digest(witness["mac"], self.mac(witness["payload"]))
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
            return {"state": "pending" if self.pending is not None else "ready"}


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

    def batch_owner(self, selection, owner_epoch=None):
        return WatcherBatchOwner(selection, self, owner_epoch)

    @staticmethod
    def mirror_rows(connection, rows, *, replace, in_transaction=False):
        mirror_change_rows(
            connection, rows, replace=replace, in_transaction=in_transaction
        )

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
    """Project changes into the control root and report a crossing move."""
    if not isinstance(events, list):
        raise ValueError("watcher events must be a list")  # noqa: TRY004
    control = PurePosixPath(control_relative)
    result = []
    crosses_control = False
    for event in events:
        if not isinstance(event, dict) or set(event) != {
            "operation", "old_path", "new_path"
        }:
            raise ValueError("watcher event is invalid")
        # Validate both endpoints before filtering, including outside paths.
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
            raise WorkbenchUnavailableError("Watcher history admission is uncertain")
        try:
            state, rows, digest = _verified_history_file(
                self.history,
                expected_state=self.verified_state if expected is None else expected,
            )
        except (OSError, ValueError, RuntimeError) as error:
            self.uncertain = True
            raise WorkbenchUnavailableError("Watcher history unavailable") from error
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
            raise WorkbenchUnavailableError("Watcher history unavailable") from error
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

    def admit(self, request):
        if self.uncertain:
            raise WorkbenchUnavailableError("Watcher history admission is uncertain")
        if not isinstance(request, dict) or set(request) != {
            "instance_id", "manifest_sha256", "owner_epoch",
            "delivery_sequence", "batch_id", "events"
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
            raise ValueError("Watcher delivery sequence is stale or unavailable")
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
            raise WorkbenchUnavailableError("Watcher history admission is uncertain")
        if not isinstance(receipt, dict):
            raise ValueError("Invalid watcher receipt")  # noqa: TRY004
        original = self.active
        if original is None or receipt not in (
            original["original_receipt"], original["receipt"]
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
            if not original.get("rebind_snapshot") or revision == original["history_revision"]:
                return original
            if original["mirror_generation"] == self.mirror_generation:
                raise WorkbenchUnavailableError("Watcher snapshot revision is stale")
        if original["sql_state"] != "uncommitted" or original.get("atom_commit") is not None:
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
            "delivery_sequence": original["original_receipt"]["delivery_sequence"],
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
        rows = []
        digest = hashlib.sha256()
        length = 0
        with os.fdopen(descriptor, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode):
                raise ValueError("Watcher history is not a regular file")
            if expected_state is not None and (
                not expected_state["present"]
                or before.st_size != expected_state["length"]
            ):
                raise ValueError("Watcher history size or presence changed")
            remaining = before.st_size
            while remaining:
                chunk = stream.read(min(remaining, 1024 * 1024))
                if not chunk:
                    raise ValueError("Watcher history changed during read")
                remaining -= len(chunk)
                digest.update(chunk)
                length += len(chunk)
            if expected_state is not None and digest.hexdigest() != expected_state["sha256"]:
                raise ValueError("Watcher history content changed")
            stream.seek(0)
            remaining = before.st_size
            while remaining:
                line = stream.readline(remaining)
                if not line:
                    raise ValueError("Watcher history changed during read")
                remaining -= len(line)
                if line.rstrip(b"\r\n"):
                    rows.append(
                        validate_change_record(json.loads(line.decode("utf-8")))
                    )
            after = os.fstat(stream.fileno())
        current = history._path.lstat()
        def version(info):
            return (
                info.st_dev, info.st_ino, info.st_size,
                info.st_mtime_ns, info.st_ctime_ns,
            )
        if (
            length != before.st_size
            or version(before) != version(after)
            or version(after) != version(current)
        ):
            raise ValueError("Watcher history changed during read")
    except (UnicodeError, json.JSONDecodeError) as error:
        raise ValueError("Watcher history unavailable") from error
    state = {
        "present": True,
        "length": length,
        "sha256": digest.hexdigest(),
    }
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
        (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns)
        != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
        or (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
        != (current.st_dev, current.st_ino, current.st_size, current.st_mtime_ns, current.st_ctime_ns)
    ):
        raise ValueError("Watcher Structure changed during binding")
    normalized = PROJECT_SELECTION.dump_python(selection, mode="json")
    normalized["structure_snapshot"] = None
    encoded = json.dumps(
        normalized, sort_keys=True, ensure_ascii=False, allow_nan=False,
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
    selection, catalog_generation, *, launch_id=None, model_pin=None,
    continuation=None, continuity_authority=None,
):
    """Bind the selected Runtime to the C59 observation sources."""
    history = WatcherChangeLog(selection.root)
    active = None
    tombstone = None
    last_sequence = 0
    delivery_fenced = False
    mirror_generation = 0
    history_uncertain = False
    sealed = False
    pending_snapshot = None
    try:
        if continuation is None:
            if continuity_authority is not None:
                raise ValueError("Unexpected watcher continuity authority")
            authority = _ContinuityAuthority(selection, history)
        else:
            authority = continuity_authority
            if not isinstance(authority, _ContinuityAuthority) or authority.scope != (
                selection.instance_id, str(selection.root),
                str(selection.control_relative), str(history._path),
            ):
                raise ValueError("Watcher continuity authority differs")
        if continuation is not None:
            if not isinstance(launch_id, str) or not launch_id:
                raise ValueError("Watcher successor launch is unavailable")
            if not isinstance(continuation, dict) or set(continuation) != {
                "handoff_id", "predecessor_catalog", "predecessor_launch_id",
                "successor", "witness"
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
                    selection, catalog_generation, model_pin
                )
                if continuation["successor"] != actual_successor:
                    raise ValueError("Watcher successor binding differs")
                try:
                    verified_state, initial_rows, _ = _verified_history_file(
                        history, expected_state=witness["payload"]["state"]
                    )
                except (OSError, ValueError, RuntimeError):
                    authority.blocked = True
                    raise
                expected = {
                    "version": 1,
                    "authority_generation": authority.generation,
                    "instance_id": selection.instance_id,
                    "root": str(selection.root),
                    "control": str(selection.control_relative),
                    "history": str(history._path),
                    "predecessor_catalog": continuation["predecessor_catalog"],
                    "predecessor_launch_id": continuation["predecessor_launch_id"],
                    "successor": actual_successor,
                    "handoff_id": continuation["handoff_id"],
                    "state": verified_state,
                }
                if witness["payload"] != expected:
                    raise ValueError("Watcher continuity witness differs")
                pending_snapshot = history._retain(initial_rows, history._now())
        else:
            verified_state, initial_rows, _ = _verified_history_file(history)
        history._set_rows(initial_rows)
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise WorkbenchUnavailableError("Watcher history unavailable") from error

    def fence_history():
        nonlocal history_uncertain
        with authority.lock:
            history_uncertain = True
            authority.blocked = True

    def verify_state():
        try:
            state, rows, digest = _verified_history_file(
                history, expected_state=verified_state
            )
        except (OSError, ValueError, RuntimeError):
            fence_history()
            raise
        if state != verified_state:
            fence_history()
            raise ValueError("Watcher history changed outside its owner")
        return rows, digest

    def read_after_write(expected_state):
        try:
            return _verified_history_file(history, expected_state=expected_state)
        except (OSError, ValueError, RuntimeError):
            fence_history()
            raise

    def seal_continuation(handoff_id, successor):
        nonlocal sealed
        if (
            sealed
            or pending_snapshot is not None
            or history_uncertain
            or active is not None
            or not isinstance(launch_id, str)
            or not launch_id
            or len(launch_id) > 128
        ):
            raise WorkbenchUnavailableError("Watcher history cannot be sealed")
        if (
            not isinstance(handoff_id, str)
            or not handoff_id
            or len(handoff_id) > 128
            or not isinstance(successor, dict)
            or set(successor) != {
                "selection_sha256", "manifest_sha256", "model_fingerprint",
                "model_descriptor_sha256", "structure_sha256",
                "catalog_generation", "root_device", "root_inode",
            }
            or any(
                not isinstance(successor[key], str)
                or not successor[key]
                or len(successor[key]) > 128
                for key in (
                    "selection_sha256", "manifest_sha256", "model_fingerprint",
                    "model_descriptor_sha256", "structure_sha256",
                    "catalog_generation",
                )
            )
            or type(successor["root_device"]) is not int
            or type(successor["root_inode"]) is not int
        ):
            raise ValueError("Invalid watcher handoff binding")
        with authority.lock:
            try:
                if authority.closed or authority.blocked or authority.pending is not None:
                    raise ValueError("Watcher continuity authority is unavailable")
                verify_state()
                root = selection.root.stat()
                if (successor["root_device"], successor["root_inode"]) != (
                    root.st_dev, root.st_ino
                ):
                    raise ValueError("Watcher successor root changed")
                payload = {
                    "version": 1,
                    "authority_generation": authority.generation,
                    "instance_id": selection.instance_id,
                    "root": str(selection.root),
                    "control": str(selection.control_relative),
                    "history": str(history._path),
                    "predecessor_catalog": catalog_generation,
                    "predecessor_launch_id": launch_id,
                    "successor": successor,
                    "handoff_id": handoff_id,
                    "state": verified_state,
                }
                witness = {"payload": payload, "mac": authority.mac(payload)}
                authority.pending = witness
            except (OSError, ValueError) as error:
                if history_uncertain or isinstance(error, OSError):
                    authority.blocked = True
                raise WorkbenchUnavailableError("Watcher history unavailable") from error
            sealed = True
            return witness

    def confirm_continuation():
        nonlocal pending_snapshot, verified_state, history_uncertain
        with authority.lock:
            if pending_snapshot is None:
                raise WorkbenchUnavailableError("Watcher continuation is unavailable")
            try:
                authority.check(continuation["witness"])
            except (KeyError, TypeError, ValueError) as error:
                raise WorkbenchUnavailableError("Watcher continuation is unavailable") from error
            try:
                if history_uncertain:
                    raise ValueError("Watcher history is uncertain")
                original, _ = verify_state()
                if original != pending_snapshot:
                    history._write(pending_snapshot)
                history._set_rows(pending_snapshot)
                expected = (
                    _written_history_state(pending_snapshot)
                    if original != pending_snapshot else verified_state
                )
                state, rows, _ = _verified_history_file(
                    history, expected_state=expected
                )
                if rows != pending_snapshot or state != expected:
                    raise ValueError("Watcher history changed during confirmation")
                verified_state = state
                authority.generation += 1
                authority.secret = secrets.token_bytes(32)
                authority.pending = None
                pending_snapshot = None
            except (OSError, ValueError, RuntimeError) as error:
                history_uncertain = True
                authority.blocked = True
                raise WorkbenchUnavailableError("Watcher history unavailable") from error

    def delivery_identity(batch, events, owner_epoch, delivery_sequence):
        if (
            not isinstance(launch_id, str)
            or str(UUID(launch_id)) != launch_id
            or UUID(launch_id).int == 0
            or owner_epoch != launch_id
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
            "instance_id": selection.instance_id,
            "manifest_sha256": selection.manifest_sha256,
            "owner_epoch": launch_id,
            "delivery_sequence": delivery_sequence,
            "batch_id": batch,
            "payload_sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
        }

    def observe(
        instance, catalog, epoch, target, *, batch=None, events=None,
        owner_epoch=None, delivery_sequence=None,
    ):
        nonlocal history_uncertain, active, verified_state, mirror_generation
        if (
            instance != selection.instance_id
            or catalog != catalog_generation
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
            if pending_snapshot is not None:
                with authority.lock:
                    authority.check(continuation["witness"])
                    if target != "startup":
                        raise ValueError("Watcher continuation is pending")
                    try:
                        verify_state()
                    except (OSError, ValueError, RuntimeError):
                        authority.blocked = True
                        raise
                    return receipt | {"watcher": ("snapshot", list(pending_snapshot))}
            if sealed:
                raise ValueError("Watcher history is fenced")
            identity = None
            if target == "watcher_batch":
                identity = delivery_identity(batch, events, owner_epoch, delivery_sequence)
                if active is None and tombstone is not None and delivery_sequence == last_sequence:
                    if tombstone["receipt"] != identity:
                        raise ValueError("Watcher batch identity changed")
                    return receipt | {
                        "delivery_receipt": tombstone["receipt"],
                        "delivery_state": tombstone["delivery_state"],
                        "sql_state": tombstone["sql_state"],
                    }
                if active is not None and active["receipt"] == identity and (
                    history_uncertain or active["sql_state"] != "uncommitted"
                ):
                    return receipt | {
                        "delivery_receipt": active["receipt"],
                        "delivery_state": "active",
                        "sql_state": active["sql_state"],
                    }
            watcher_target = target in {
                "startup", "all", "change_log", "watcher_batch"
            }
            if history_uncertain and watcher_target:
                raise ValueError("Watcher history is fenced")
            if watcher_target:
                previous_rows, previous_digest = verify_state()
                history._set_rows(previous_rows)
                if history._path.resolve() != history._path:
                    raise ValueError(
                        "Watcher history path differs from its Project"
                    )
            if target == "watcher_batch":
                if active is not None and active["receipt"] != identity:
                    raise ValueError("Watcher delivery is unresolved")
                if (
                    active is not None
                    and active["history_state"] != verified_state
                    and active["mirror_generation"] == mirror_generation
                ):
                    raise ValueError("Watcher delivery history is stale")
                if active is None and (
                    delivery_fenced or delivery_sequence != last_sequence + 1
                ):
                    raise ValueError("Watcher delivery sequence is stale or unavailable")
                try:
                    prior = active["accepted"] if active is not None else None
                    snapshot_retry = (
                        active is not None
                        and active["mirror_generation"] != mirror_generation
                    )
                    accepted = _append_selected_batch(
                        history,
                        batch,
                        events,
                        prior,
                        selection.control_relative,
                    )
                except (OSError, RuntimeError):
                    fence_history()
                    raise
                key, mode, rows, crosses_control = accepted
                if (
                    crosses_control
                    and active is not None
                    and epoch < active["crossing_epoch"]
                ):
                    raise ValueError("Watcher crossing Atom epoch is stale")
                if prior is not None or (mode == "delta" and not rows):
                    expected = verified_state
                elif mode == "snapshot":
                    expected = _written_history_state(rows)
                else:
                    expected = _written_history_state(
                        rows, prefix=previous_digest,
                        prefix_length=verified_state["length"],
                    )
                state, actual, _ = read_after_write(expected)
                if actual != history._cached_rows() or state != expected:
                    fence_history()
                    raise ValueError("Watcher history changed during admission")
                verified_state = state
                if active is None:
                    active = {
                        "receipt": identity, "accepted": accepted,
                        "sql_state": "uncommitted", "delivery_state": "active",
                        "history_state": state,
                        "mirror_generation": mirror_generation,
                    }
                elif snapshot_retry:
                    accepted = (key, "snapshot", actual, crosses_control)
                    active["accepted"] = accepted
                    active["history_state"] = state
                    active["mirror_generation"] = mirror_generation
                    mode, rows = "snapshot", actual
                if crosses_control:
                    active["crossing_epoch"] = epoch
                    mode, rows = "snapshot", actual
                receipt["watcher"] = mode, rows
                receipt["batch"] = batch
                receipt["delivery_receipt"] = active["receipt"]
                receipt["delivery_state"] = "active"
                receipt["sql_state"] = active["sql_state"]
            elif target in {"startup", "all", "change_log"}:
                if target in {"all", "change_log"}:
                    mirror_generation += 1
                try:
                    rows, changed = history.prune()
                except (OSError, ValueError, RuntimeError):
                    fence_history()
                    raise
                expected = (
                    _written_history_state(rows) if changed else verified_state
                )
                state, actual, _ = read_after_write(expected)
                if actual != rows or state != expected:
                    fence_history()
                    raise ValueError("Watcher history changed during retention")
                verified_state = state
                receipt["watcher"] = "snapshot", rows
        except (OSError, ValueError, RuntimeError) as error:
            raise WorkbenchUnavailableError(
                "Watcher history unavailable"
            ) from error

        # The reviewed Current store initializes these owner-local snapshots
        # as empty. Its setter inputs have no production caller on this basis.
        for role in ("live_runs", "runtime_diagnostics"):
            if target in {"all", role}:
                receipt[role] = ()
        return receipt

    def mark_sql_state(delivery_receipt, state):
        if active is None or active["receipt"] != delivery_receipt:
            raise ValueError("Unknown watcher receipt")
        if state not in {"committed", "unknown"}:
            raise ValueError("Invalid watcher SQL state")
        if active["sql_state"] == "committed" and state != "committed":
            raise ValueError("Watcher SQL state cannot regress")
        if state == "committed":
            try:
                verify_state()
            except (OSError, ValueError, RuntimeError) as error:
                raise WorkbenchUnavailableError("Watcher history unavailable") from error
        active["sql_state"] = state

    def acknowledge(delivery_receipt, disposition):
        nonlocal active, tombstone, last_sequence, delivery_fenced
        if disposition not in {"completed", "fenced"}:
            raise ValueError("Invalid watcher acknowledgement")
        if active is None:
            if (
                tombstone is not None
                and tombstone["receipt"] == delivery_receipt
                and tombstone["delivery_state"] == disposition
            ):
                return {"receipt": delivery_receipt, "disposition": disposition}
            raise ValueError("Unknown watcher acknowledgement")
        if active["receipt"] != delivery_receipt:
            raise ValueError("Unknown watcher receipt")
        if disposition == "completed":
            if active["sql_state"] != "committed":
                raise ValueError("Watcher SQL commit is not confirmed")
            try:
                verify_state()
            except (OSError, ValueError, RuntimeError) as error:
                raise WorkbenchUnavailableError("Watcher history unavailable") from error
        last_sequence = delivery_receipt["delivery_sequence"]
        tombstone = {
            "receipt": active["receipt"], "sql_state": active["sql_state"],
            "delivery_state": disposition,
        }
        active = None
        delivery_fenced = disposition == "fenced"
        return {"receipt": delivery_receipt, "disposition": disposition}

    observe.ack = acknowledge
    observe.mark_sql_state = mark_sql_state
    observe.seal_continuation = seal_continuation
    observe.confirm_continuation = confirm_continuation
    observe.continuity_handle = authority
    observe.close_continuity = authority.close
    observe.continuity_status = authority.status
    return observe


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
