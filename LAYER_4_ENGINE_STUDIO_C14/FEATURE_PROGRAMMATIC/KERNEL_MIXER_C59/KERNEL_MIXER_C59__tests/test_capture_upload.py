"""Read a sealed upload larger than DuckDB's memory budget."""

from contextlib import closing, nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from uuid import uuid4

import duckdb

from ..capture_upload import read_capture_upload


class CaptureUploadTests(TestCase):
    def setUp(self):
        area = self.enterContext(TemporaryDirectory())
        self.db = self.enterContext(
            closing(
                duckdb.connect(
                    str(Path(area) / "capture.duckdb"),
                    config={"threads": 1, "temp_directory": ""},
                )
            )
        )
        self.db.execute("""
            CREATE SCHEMA stg;
            CREATE SCHEMA ops;
            CREATE TABLE ops.capture_uploads (
                generation UUID PRIMARY KEY, part_count BIGINT, submission VARCHAR
            );
            CREATE TABLE stg.capture_parts (
                generation UUID, ordinal BIGINT, payload BLOB,
                PRIMARY KEY (generation, ordinal)
            );
        """)
        self.generation = str(uuid4())

    def test_upload_larger_than_memory_streams_by_part(self):
        count = 4608
        self.db.execute(
            """
            INSERT INTO stg.capture_parts
            SELECT ?::UUID, i, encode(repeat(sha256(i::VARCHAR), 1024))
            FROM range(?) AS parts(i)
            """,
            [self.generation, count],
        )
        self.db.execute(
            "INSERT INTO ops.capture_uploads VALUES (?, ?, 'sealed')",
            [self.generation, count],
        )
        self.db.execute("CHECKPOINT; SET memory_limit='256MB'")

        def consume(submission, stream):
            self.assertEqual("sealed", submission)
            for _ in range(count):
                self.assertEqual(65536, len(stream.read(65536)))
            self.assertEqual(b"", stream.read(1))

        read_capture_upload(
            lambda: nullcontext(self.db), self.generation, consume
        )

    def test_ordinal_gap_refuses_before_consumer_runs(self):
        self.db.execute(
            "INSERT INTO ops.capture_uploads VALUES (?, 2, 'sealed')",
            [self.generation],
        )
        self.db.executemany(
            "INSERT INTO stg.capture_parts VALUES (?, ?, ?)",
            [(self.generation, 0, b"first"), (self.generation, 2, b"third")],
        )
        with self.assertRaisesRegex(ValueError, "Incomplete capture upload"):
            read_capture_upload(
                lambda: nullcontext(self.db),
                self.generation,
                lambda *_: self.fail("Consumer ran on an incomplete upload"),
            )
