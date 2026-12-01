"""Read an immutable, complete capture from the owned Project database."""

from contextlib import closing
from io import BufferedReader, RawIOBase

_PAGE_PARTS = 16
_PART_BYTES = 64 * 1024


class _CaptureBytes(RawIOBase):
    def __init__(self, parts, count):
        super().__init__()
        self._parts = parts
        self._count = count
        self._ordinal = 0
        self._pending = memoryview(b"")

    def readable(self):
        return True

    def readinto(self, buffer):
        if not self._pending:
            part = next(self._parts, None)
            if part is None and self._ordinal == self._count:
                return 0
            if (
                part is None
                or part[0] != self._ordinal
                or self._ordinal >= self._count
                or not part[1]
            ):
                raise ValueError("Incomplete capture upload")
            self._pending = memoryview(part[1])
            self._ordinal += 1
        length = min(len(buffer), len(self._pending))
        buffer[:length] = self._pending[:length]
        self._pending = self._pending[length:]
        return length


def _ordered_parts(cursor, generation, count):
    """Keep ordering on metadata and read each BLOB by its pinned row ID."""
    for start in range(0, count, _PAGE_PARTS):
        rows = cursor.execute(
            """
            SELECT ordinal, rowid FROM stg.capture_parts
            WHERE generation = ?::UUID AND ordinal >= ? AND ordinal < ?
            ORDER BY ordinal
            """,
            [generation, start, min(start + _PAGE_PARTS, count)],
        ).fetchall()
        for ordinal, rowid in rows:
            payload = cursor.execute(
                """
                SELECT CASE WHEN octet_length(payload) <= ? THEN payload END
                FROM stg.capture_parts WHERE rowid = ?
                """,
                [_PART_BYTES, rowid],
            ).fetchone()
            yield ordinal, payload[0] if payload is not None else None


def _require_complete(cursor, generation, expected):
    bounds = cursor.execute(
        "SELECT count(*), min(ordinal), max(ordinal) FROM stg.capture_parts "
        "WHERE generation = ?::UUID",
        [generation],
    ).fetchone()
    if bounds != (
        (expected, 0, expected - 1) if expected else (0, None, None)
    ):
        raise ValueError("Incomplete capture upload")


def read_capture_upload(database, generation, receive):
    with database() as connection:
        cursor = connection.cursor()
    with closing(cursor):
        cursor.execute("BEGIN TRANSACTION READ ONLY")
        try:
            upload = cursor.execute(
                "SELECT part_count, submission FROM ops.capture_uploads "
                "WHERE generation = ?::UUID",
                [generation],
            ).fetchone()
            if upload is None:
                raise ValueError("Capture upload is unavailable")
            count, submission = upload
            _require_complete(cursor, generation, count)
            parts = _ordered_parts(cursor, generation, count)
            with BufferedReader(_CaptureBytes(parts, count)) as stream:
                return receive(submission, stream)
        finally:
            cursor.execute("ROLLBACK")
