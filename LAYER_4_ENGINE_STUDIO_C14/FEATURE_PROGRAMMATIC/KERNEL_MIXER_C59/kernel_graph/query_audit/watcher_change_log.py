"""Bounded durable watcher observations for one Workbench Project."""

from __future__ import annotations

import datetime as dt
import json
import sys
from typing import Any
from pathlib import Path, PurePosixPath

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    settings.project.project__shared import (
        console_state_path,
    )  # fmt: skip

from ...errors import WorkbenchUnavailableError


_OPERATIONS = {"create", "update", "rename", "move", "remove"}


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


def _append_selected_batch(history, batch, events, previous):
    if not batch or not events:
        raise ValueError("Watcher batch evidence is unavailable")
    key = batch, json.dumps(events, sort_keys=True)
    if previous is not None and previous[0][0] == batch:
        if previous[0] != key:
            raise ValueError("Watcher batch identity changed")
        return previous
    history._set_rows(history._read())
    retained, additions, replace = history.append_delta(events, atomic=True)
    return (
        (key, "snapshot", retained) if replace else (key, "delta", additions)
    )


def selected_observation_owner(selection, catalog_generation):
    """Bind the selected Runtime to the C59 observation sources."""
    history = WatcherChangeLog(selection.root)
    last_batch = None

    def observe(instance, catalog, epoch, target, *, batch=None, events=None):
        nonlocal last_batch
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
            if target in {"startup", "all", "change_log", "watcher_batch"}:
                if history._path.resolve() != history._path:
                    raise ValueError(
                        "Watcher history path differs from its Project"
                    )
            if target == "watcher_batch":
                last_batch = _append_selected_batch(
                    history, batch, events, last_batch
                )
                _key, mode, rows = last_batch
                receipt["watcher"] = mode, rows
                receipt["batch"] = batch
            elif target in {"startup", "all", "change_log"}:
                history._set_rows(history._read())
                rows, _ = history.prune()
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
