"""Two-day Workbench query-attempt log without result data."""

from __future__ import annotations

import csv
import datetime as dt
import fcntl
import json
import os
import stat
import sys
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    settings.project.project__shared import (
    console_state_path,
)  # fmt: skip


class QueryLog:
    """Persist temporary attempt metadata for one selected Project."""

    _TTL = dt.timedelta(hours=48)

    def __init__(self, root: Path) -> None:
        runtime = console_state_path(Path(root))
        self._directory = runtime / "query_log"
        self._legacy_path = runtime / "query-log.json"
        self._lock = threading.RLock()
        self._submit_lock = threading.Lock()
        self._writer = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="workbench-query-log"
        )
        self._closed = False
        self._on_record: Callable[[dict[str, Any]], None] | None = None

    def engine_directory(self) -> Path:
        """Prepare the private engine history directory for this Project."""
        if self._directory.is_symlink():
            raise ValueError("query log is unavailable")
        self._directory.mkdir(parents=True, exist_ok=True)
        directory = self._directory / "duckdb"
        directory.mkdir(mode=0o700, exist_ok=True)
        info = directory.lstat()
        if (
            not stat.S_ISDIR(info.st_mode)
            or info.st_uid != os.getuid()
            or info.st_mode & 0o077
            or directory.resolve() != directory
        ):
            raise ValueError("query log is unavailable")
        return directory

    @staticmethod
    def _now() -> dt.datetime:
        return dt.datetime.now(dt.UTC)

    @staticmethod
    def _record(value: object) -> dict[str, Any]:
        keys = {
            "log_id",
            "at",
            "sql",
            "outcome",
            "error",
            "row_count",
            "column_count",
        }
        if (
            not isinstance(value, dict)
            or set(value) != keys
            or not all(
                isinstance(value[key], str)
                for key in ("log_id", "at", "sql", "outcome")
            )
        ):
            raise ValueError("query log is unavailable")
        if (
            value["outcome"] not in {"success", "failed"}
            or value["error"] is not None
            and not isinstance(value["error"], str)
        ):
            raise ValueError("query log is unavailable")
        for key in ("row_count", "column_count"):
            if value[key] is not None and (
                isinstance(value[key], bool) or not isinstance(value[key], int)
            ):
                raise ValueError("query log is unavailable")
        return dict(value)

    @staticmethod
    def _at(record: dict[str, Any]) -> dt.datetime:
        try:
            value = dt.datetime.fromisoformat(record["at"])
        except ValueError as error:
            raise ValueError("query log is unavailable") from error
        if value.tzinfo is None:
            raise ValueError("query log is unavailable")
        return value

    def _hour_path(self, at: dt.datetime) -> Path:
        value = at.astimezone(dt.UTC)
        return self._directory / value.strftime("query-log-%Y-%m-%d-%H.ndjson")

    def _read_hour(self, path: Path) -> list[dict[str, Any]]:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as error:
            raise ValueError("query log is unavailable") from error
        try:
            return [self._record(json.loads(line)) for line in lines if line]
        except json.JSONDecodeError as error:
            raise ValueError("query log is unavailable") from error

    def _read_legacy(self) -> list[dict[str, Any]]:
        if not self._legacy_path.exists():
            return []
        try:
            value = json.loads(self._legacy_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise ValueError("query log is unavailable") from error
        if not isinstance(value, list):
            raise ValueError("query log is unavailable")
        return [self._record(item) for item in value]

    @classmethod
    def _retain(
        cls, records: list[dict[str, Any]], now: dt.datetime
    ) -> list[dict[str, Any]]:
        cutoff = now - cls._TTL
        return [record for record in records if cls._at(record) > cutoff]

    @staticmethod
    def _write_hour(path: Path, records: list[dict[str, Any]]) -> None:
        if not records:
            path.unlink(missing_ok=True)
            return
        content = "".join(
            json.dumps(record, ensure_ascii=False, separators=(",", ":"))
            + "\n"
            for record in records
        )
        path.write_text(content, encoding="utf-8")

    def _hourly_records(self, now: dt.datetime) -> list[dict[str, Any]]:
        if not self._directory.is_dir():
            return []
        retained: list[dict[str, Any]] = []
        for path in sorted(self._directory.glob("query-log-*.ndjson")):
            records = self._read_hour(path)
            current = self._retain(records, now)
            if current != records:
                self._write_hour(path, current)
            retained.extend(current)
        return retained

    @staticmethod
    def _engine_item(path: Path, index: int, row: dict) -> dict[str, Any]:
        timestamp, sql = row.get("timestamp"), row.get("message")
        if not isinstance(timestamp, str) or not isinstance(sql, str):
            raise ValueError("query log is unavailable")
        return {
            "log_id": str(
                uuid.uuid5(
                    uuid.NAMESPACE_URL,
                    f"{path.name}:{index}:{timestamp}:{sql}",
                )
            ),
            "at": timestamp,
            "sql": sql,
            "outcome": None,
            "error": None,
            "row_count": None,
            "column_count": None,
        }

    @staticmethod
    def _remove_expired_engine(path: Path, stream, info) -> None:
        guard_path = path.with_suffix(".lock")
        try:
            guard_fd = os.open(guard_path, os.O_RDONLY | os.O_NOFOLLOW)
        except FileNotFoundError:
            # Older C115 processes hold the retention lock on the CSV.
            QueryLog._remove_locked_engine(path, stream.fileno(), info)
            return
        with os.fdopen(guard_fd, "rb") as guard:
            guard_info = os.fstat(guard.fileno())
            if not stat.S_ISREG(guard_info.st_mode) or guard_info.st_nlink != 1:
                raise ValueError("query log lock is unavailable")
            if QueryLog._remove_locked_engine(path, guard.fileno(), info):
                observed = guard_path.lstat()
                if (observed.st_dev, observed.st_ino) == (
                    guard_info.st_dev, guard_info.st_ino
                ):
                    guard_path.unlink()

    @staticmethod
    def _remove_locked_engine(path: Path, fd: int, info) -> bool:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        try:
            observed = path.lstat()
        except FileNotFoundError:
            return False
        if (observed.st_dev, observed.st_ino) == (info.st_dev, info.st_ino):
            path.unlink()
            return True
        return False

    def _engine_file(
        self, path: Path, now: dt.datetime
    ) -> list[dict[str, Any]]:
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
            with os.fdopen(fd, "r", encoding="utf-8", newline="") as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("query log is unavailable")
                rows = csv.DictReader(stream, strict=True)
                items = [
                    self._engine_item(path, index, row)
                    for index, row in enumerate(rows)
                    if row.get("type") == "QueryLog"
                ]
                current = self._retain(items, now)
                if (
                    not current
                    and info.st_mtime < (now - self._TTL).timestamp()
                ):
                    self._remove_expired_engine(path, stream, info)
                return current
        except (OSError, UnicodeError, csv.Error) as error:
            raise ValueError("query log is unavailable") from error

    def _engine_records(self, now: dt.datetime) -> list[dict[str, Any]]:
        directory = self._directory / "duckdb"
        if not directory.exists() and not directory.is_symlink():
            return []
        info = directory.lstat()
        if (
            self._directory.is_symlink()
            or not stat.S_ISDIR(info.st_mode)
            or info.st_uid != os.getuid()
            or info.st_mode & 0o077
        ):
            raise ValueError("query log is unavailable")
        result = []
        for path in sorted(directory.glob("duckdb-query-*.csv")):
            result.extend(self._engine_file(path, now))
        return result

    def _retained(self, now: dt.datetime) -> list[dict[str, Any]]:
        return (
            self._hourly_records(now)
            + self._retain(self._read_legacy(), now)
            + self._engine_records(now)
        )

    def _new_record(
        self, sql: str, result: dict[str, Any], now: dt.datetime
    ) -> dict[str, Any]:
        if not isinstance(sql, str):
            raise ValueError("SQL must be a string")
        return {
            "log_id": str(uuid.uuid7()),
            "at": now.isoformat(),
            "sql": sql,
            "outcome": "success"
            if result["status"] == "success"
            else "failed",
            "error": result["error"],
            "row_count": result["row_count"],
            "column_count": result["column_count"],
        }

    def _append_record(self, record: dict[str, Any], now: dt.datetime) -> None:
        with self._lock:
            self._hourly_records(now)
            path = self._hour_path(self._at(record))
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("a", encoding="utf-8") as handle:
                    handle.write(
                        json.dumps(
                            record, ensure_ascii=False, separators=(",", ":")
                        )
                        + "\n"
                    )
            except (OSError, UnicodeError) as error:
                raise ValueError("query log is unavailable") from error
            if self._on_record is not None:
                self._on_record(dict(record))

    def bind(
        self, on_record: Callable[[dict[str, Any]], None]
    ) -> list[dict[str, Any]]:
        "Bind a consumer and read existing records without rewriting the log."
        with self.snapshot() as records:
            self._on_record = on_record
            return records

    @contextmanager
    def snapshot(self):
        """Hold the log steady while a consumer replaces its mirror."""
        with self._lock:
            records = []
            if self._directory.is_dir():
                for path in sorted(self._directory.glob("query-log-*.ndjson")):
                    records.extend(self._read_hour(path))
            records.extend(self._read_legacy())
            now = self._now()
            yield self._retain(records, now) + self._engine_records(now)

    def append(self, sql: str, result: dict[str, Any]) -> dict[str, Any]:
        now = self._now()
        record = self._new_record(sql, result, now)
        self._append_record(record, now)
        return record

    def _append_background(
        self, record: dict[str, Any], now: dt.datetime
    ) -> None:
        try:
            self._append_record(record, now)
        except Exception as error:
            print(f"query log failed: {error}", file=sys.stderr)

    def append_async(self, sql: str, result: dict[str, Any]) -> dict[str, Any]:
        now = self._now()
        record = self._new_record(sql, result, now)
        with self._submit_lock:
            if self._closed:
                raise ValueError("query log is unavailable")
            self._writer.submit(self._append_background, record, now)
        return record

    def close(self) -> None:
        with self._submit_lock:
            if self._closed:
                return
            self._closed = True
        self._writer.shutdown(wait=True)

    @staticmethod
    def _limit(value: object) -> int:
        if (
            isinstance(value, bool)
            or not isinstance(value, int)
            or not 1 <= value <= 1000
        ):
            raise ValueError("limit must be an integer from 1 to 1000")
        return value

    def list(self, limit: object = 20) -> dict[str, list[dict[str, Any]]]:
        limit = self._limit(limit)
        with self._lock:
            records = sorted(
                self._retained(self._now()), key=self._at, reverse=True
            )
        return {"items": records[:limit]}

    def get(self, log_id: object) -> dict[str, Any]:
        if not isinstance(log_id, str) or not log_id:
            raise ValueError("log_id must be a non-empty string")
        with self._lock:
            for record in self._retained(self._now()):
                if record["log_id"] == log_id:
                    return record
        raise ValueError("unknown log_id")
