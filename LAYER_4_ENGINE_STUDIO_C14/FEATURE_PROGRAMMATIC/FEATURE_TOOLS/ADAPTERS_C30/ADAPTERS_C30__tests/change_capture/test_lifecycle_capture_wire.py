"""Check the retained capture passed to the Atom Lifecycle worker."""

from dataclasses import fields
from datetime import date, datetime, timezone
from io import BytesIO
import json
from unittest import TestCase

from ...sources.capture.capture__shared import NativeCapture
from ...sources.capture.lifecycle_capture_wire__pub import (
    lifecycle_capture_records,
    read_lifecycle_capture,
)


class LifecycleCaptureWireTest(TestCase):
    @staticmethod
    def _stream(capture, *, complete=True):
        stream = BytesIO()
        for row in lifecycle_capture_records(capture):
            stream.write(json.dumps(row).encode() + b"\n")
        if complete:
            stream.write(b"null\n")
        stream.seek(0)
        return stream

    def test_preserves_capture_types_and_mapping_keys(self):
        capture = NativeCapture(
            [
                {
                    "_content_bytes": b" Markdown body \r\n",
                    "header_json": {
                        "updated_at": datetime(
                            2026, 11, 30, tzinfo=timezone.utc
                        ),
                        "dates": [date(2026, 11, 30), "2026-11-30"],
                        "@": ["bytes", "abc"],
                        "@@": {"nested": ("value", 42)},
                    },
                }
            ],
            [{"source_ref": "AN-S-1"}],
            {"bad.md": "Missing Header"},
            {"source.md": (1, 2, 3, 4)},
            ingestion_issues=[{"relative_path": "bad.md"}],
            carrier_hashes={"source.md": "a" * 64},
            status_domains={"S": {"active", "draft"}},
            classified_templates={"bad.md": "axiom"},
        )
        returned = read_lifecycle_capture(self._stream(capture))
        for field in fields(capture):
            with self.subTest(field=field.name):
                self.assertEqual(
                    getattr(capture, field.name), getattr(returned, field.name)
                )

    def test_requires_the_end_of_capture(self):
        capture = NativeCapture([], [], {})
        with self.assertRaisesRegex(
            ValueError, "Incomplete lifecycle capture"
        ):
            read_lifecycle_capture(self._stream(capture, complete=False))
