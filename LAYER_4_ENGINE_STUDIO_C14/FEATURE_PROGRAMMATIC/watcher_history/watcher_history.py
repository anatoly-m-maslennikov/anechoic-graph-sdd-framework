"""Guarded watcher history and selected continuity for one Project."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    settings.project.project__shared import (
    console_state_path,
)  # fmt: skip

from . import _continuity_binding, _records, _retained_file
from ._selected_owner import _SelectedObservationOwner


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
        WatcherChangeLog(selection.root),
    )


def validate_change_record(value: object) -> dict[str, str | None]:
    return _records.validate_change_record(value)


def _history_events(control_relative, events):
    return _records._history_events(control_relative, events)


def _verified_history_file(history, *, expected_state=None):
    """Read and validate one exact canonical file state for handoff."""
    return _retained_file._verified_history_file(
        history, expected_state=expected_state
    )


def _written_history_state(rows, *, prefix=None, prefix_length=0):
    return _retained_file._written_history_state(
        rows, prefix=prefix, prefix_length=prefix_length
    )


def _successor_binding(selection, catalog_generation, model_pin):
    return _continuity_binding._successor_binding(
        selection, catalog_generation, model_pin
    )
