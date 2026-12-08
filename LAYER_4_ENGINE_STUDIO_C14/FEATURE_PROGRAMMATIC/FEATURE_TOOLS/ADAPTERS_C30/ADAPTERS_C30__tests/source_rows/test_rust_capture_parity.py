"""Compare Rust-backed C30 reads to the Python capture contract."""

from contextlib import redirect_stderr
from io import StringIO
import os
from pathlib import PurePosixPath
import shutil
import unittest
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    ADAPTERS_C30__tests.ADAPTERS_C30__tests__shared import (
        NativeCaptureFixture,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    sources.capture.rust_capture__pub import RustCapture  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    sources.inventory.native_source_rows__pub import capture_native  # fmt: skip


_CARRIER = """---
atom_family: SPEC
atom_id: AN-S-20
container: {component: C0}
context: {template: statement, viewpoint: SPEC}
state: {status: active, version: 1, updated_at: 2026-12-01T00:00:00Z}
---
## Summary

Typed source
"""


class RustCaptureParityTests(NativeCaptureFixture, unittest.TestCase):
    def test_selected_reads_and_capture_rows_match_python(self):
        configured = os.environ.get("ANECHOIC_ATOM_INGEST")
        executable = shutil.which(configured or "anechoic-atom-ingest")
        if not executable or configured == "python":
            self.skipTest("Rust Atom Loader is unavailable")
        source = self.control / "AN-S-20--typed-source.md"
        source.write_bytes(_CARRIER.replace("\n", "\r\n").encode())
        (self.control / "AN-S-21--broken.md").write_text("Missing frontmatter")
        (self.control / "AN-S-22--duplicate.md").write_text(
            "---\nkey: first\nkey: second\n---\n"
        )
        archive = self.control / "09_archived"
        archive.mkdir()
        (archive / "AN-S-23@1--archive.md").write_text(
            _CARRIER.replace("AN-S-20", "AN-S-23").replace(
                "active", "archived"
            )
        )
        self._assert_parity(executable, source)

    def _assert_parity(self, executable, source):
        with patch.dict(os.environ, {"ANECHOIC_ATOM_INGEST": "python"}):
            python = capture_native(self.selection)
        log = StringIO()
        with (
            patch.dict(
                os.environ,
                {
                    "ANECHOIC_ATOM_INGEST": executable,
                    "ANECHOIC_STARTUP_TIMING": "1",
                },
            ),
            redirect_stderr(log),
        ):
            rust = capture_native(self.selection)
        self.assertIn(
            '"loader":"rust","phase":"atom_loader_started"', log.getvalue()
        )
        self.assertEqual(python, rust)
        source.write_text(_CARRIER + "\nA changed body.\n")
        paths = {PurePosixPath(source.relative_to(self.root))}
        observed = []
        read_rows = RustCapture.rows

        def tracked(loader, requested, reader, **kwargs):
            requested = tuple(requested)
            observed.extend(requested)
            yield from read_rows(loader, requested, reader, **kwargs)

        with patch.dict(os.environ, {"ANECHOIC_ATOM_INGEST": "python"}):
            expected = capture_native(
                self.selection, previous=python, paths=paths
            )
        with (
            patch.dict(os.environ, {"ANECHOIC_ATOM_INGEST": executable}),
            patch.object(RustCapture, "rows", tracked),
        ):
            actual = capture_native(self.selection, previous=rust, paths=paths)
        self.assertEqual(expected, actual)
        self.assertEqual([source], observed)
