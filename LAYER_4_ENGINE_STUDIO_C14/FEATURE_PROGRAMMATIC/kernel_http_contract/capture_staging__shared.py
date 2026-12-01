"""Bounded SQL transfer of complete Project capture generations."""

from base64 import b64encode
from itertools import batched

# The SQL endpoint accepts 256 statements and 16 MiB per request. Limit
# both the statement count and encoded bytes independently of carrier size.
_PART_BYTES = 64 * 1024
_BATCH_PARTS = 32
_INSERT = """
INSERT INTO stg.capture_parts (generation, ordinal, payload)
SELECT ?::UUID, part.ordinal, from_base64(part.payload)
FROM unnest(?::STRUCT(ordinal BIGINT, payload VARCHAR)[]) AS t(part)
"""
_COMPLETE = """
INSERT INTO ops.capture_uploads (generation, part_count, submission)
SELECT ?::UUID, CASE WHEN count(*) = ? THEN count(*)
    ELSE error('Incomplete capture upload') END, ?
FROM stg.capture_parts
WHERE generation = ?::UUID
"""
_CREATE = (
    "CREATE SCHEMA IF NOT EXISTS stg",
    "CREATE SCHEMA IF NOT EXISTS ops",
    """
CREATE TABLE IF NOT EXISTS stg.capture_parts (
    generation UUID NOT NULL,
    ordinal BIGINT NOT NULL CHECK (ordinal >= 0),
    payload BLOB NOT NULL,
    PRIMARY KEY (generation, ordinal)
)
""",
    """
CREATE TABLE IF NOT EXISTS ops.capture_uploads (
    generation UUID PRIMARY KEY,
    part_count BIGINT NOT NULL CHECK (part_count >= 0),
    submission VARCHAR NOT NULL
)
""",
)
_DELETE = (
    "DELETE FROM ops.capture_uploads WHERE generation = ?::UUID",
    "DELETE FROM stg.capture_parts WHERE generation = ?::UUID",
)


def capture_staging_schema() -> list[dict]:
    return [{"sql": statement, "parameters": []} for statement in _CREATE]


def prepare_capture_staging(writer):
    # The new Kernel has exclusive ownership of this Project database.
    # Finish setup by retiring transport rows left by the previous process.
    writer.execute(
        capture_staging_schema()
        + [
            {"sql": "DELETE FROM ops.capture_uploads", "parameters": []},
            {"sql": "DELETE FROM stg.capture_parts", "parameters": []},
        ]
    )


def _parts(frames):
    part = bytearray()
    for frame in frames:
        remaining = memoryview(frame)
        while remaining:
            length = min(len(remaining), _PART_BYTES - len(part))
            part.extend(remaining[:length])
            remaining = remaining[length:]
            if len(part) == _PART_BYTES:
                yield b64encode(part).decode("ascii")
                part.clear()
    if part:
        yield b64encode(part).decode("ascii")


def append_capture(writer, generation, frames, *, start=0):
    """Append bounded batches while the upload remains unlisted."""
    count = start
    for batch in batched(enumerate(_parts(frames), start), _BATCH_PARTS):
        writer.execute(
            [
                {
                    "sql": _INSERT,
                    "parameters": [
                        generation,
                        [
                            {"ordinal": ordinal, "payload": payload}
                            for ordinal, payload in batch
                        ],
                    ],
                }
            ]
        )
        count += len(batch)
    return count


def seal_capture(writer, generation, submission, count):
    writer.execute(
        [
            {
                "sql": _COMPLETE,
                "parameters": [generation, count, submission, generation],
            }
        ]
    )


def stage_capture(writer, generation, submission, frames):
    count = append_capture(writer, generation, frames)
    seal_capture(writer, generation, submission, count)


def discard_capture(writer, generation):
    writer.execute(
        [
            {"sql": statement, "parameters": [generation]}
            for statement in _DELETE
        ]
    )
