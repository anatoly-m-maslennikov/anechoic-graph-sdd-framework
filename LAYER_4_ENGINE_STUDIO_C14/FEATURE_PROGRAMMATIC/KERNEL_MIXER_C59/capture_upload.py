"""Read an immutable, complete capture from the owned Project database."""

from contextlib import closing
from io import BufferedReader, RawIOBase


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
            part = self._parts.fetchone()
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


def read_capture_upload(database, generation, receive):
    # A duplicate cursor keeps the admitted query connection free while
    # decoding. Both selects use the same snapshot.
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
            parts = cursor.execute(
                "SELECT ordinal, payload FROM stg.capture_parts "
                "WHERE generation = ?::UUID ORDER BY ordinal",
                [generation],
            )
            with BufferedReader(_CaptureBytes(parts, count)) as stream:
                return receive(submission, stream)
        finally:
            cursor.execute("ROLLBACK")
