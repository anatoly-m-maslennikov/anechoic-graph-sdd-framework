"""Check the opt-in native bridge against the Python source contract."""

import os
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from .. import realization_graph_cli
from ..SOURCE_CAPTURE import SOURCE_CAPTURE__shared as source


class RustCaptureTests(unittest.TestCase):
    def setUp(self):
        if source._rust_binary() is None:
            self.skipTest("set ANECHOIC_C61_CAPTURE_BIN for Rust parity")
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()

    def compare(self, previous=None, changes=None):
        with patch.dict(os.environ, {"ANECHOIC_C61_CAPTURE_BIN": ""}):
            python = source.capture(self.root, previous, changes=changes)
        rust = source.capture(self.root, previous, changes=changes)
        self.assertEqual(python, rust)
        return rust

    def test_sites_batches_and_watcher_changes(self):
        path = self.root / "source.py"
        path.write_text(
            "from .helpers import run as forwarded, modified\n"
            "def change():\n    global modified\n"
            "# import-graph: previous-image\n"
            "import external\n"
            "label = 'é'; import location\n" + "import repeated\n" * 2050
        )
        (self.root / "broken.py").write_text("from .\n")
        (self.root / "legacy.py").write_bytes(
            b"# coding: latin-1\n# Caf\xe9\n"
        )
        with redirect_stderr(StringIO()) as diagnostics:
            original = self.compare()
        self.assertEqual(len(original["source.py"].imports), 2054)
        self.assertEqual(
            original["source.py"].forwarded, (("forwarded", "run", 1, 0),)
        )
        errors = diagnostics.getvalue().splitlines()
        self.assertEqual(len(errors), 2)
        self.assertEqual(errors[0], errors[1])
        self.assertEqual(original["broken.py"].status, "parse_error")
        self.assertEqual(original["legacy.py"].status, "parsed")

        path.write_text("from .helpers import edited\n")
        edited = self.compare(original, [{"new_path": path.name}])
        self.assertEqual(edited["source.py"].imports[0].name, "edited")
        moved = path.rename(self.root / "moved.py")
        renamed = self.compare(
            edited, [{"old_path": path.name, "new_path": moved.name}]
        )
        self.assertNotIn(path.name, renamed)
        self.assertIn(moved.name, renamed)
        moved.unlink()
        self.assertNotIn(
            moved.name, self.compare(renamed, [{"old_path": moved.name}])
        )

    def test_reports_the_actual_staged_source(self):
        (self.root / "main.py").write_text("import pathlib\n")
        with (
            patch.dict(os.environ, {"ANECHOIC_STARTUP_TIMING": "1"}),
            redirect_stderr(StringIO()) as diagnostics,
        ):
            self.compare()
        self.assertIn(
            '"phase": "realization_loader_staged"', diagnostics.getvalue()
        )
        self.assertIn('"loader": "rust"', diagnostics.getvalue())
        self.assertIn('"source_count": 1', diagnostics.getvalue())

    def test_retains_python_read_failures(self):
        broken = self.root / "unreadable.py"
        broken.write_bytes(b"# coding: latin-1\n")
        read = Path.read_bytes

        def read_bytes(path):
            if path == broken:
                raise PermissionError("fixture read failure")
            return read(path)

        with patch.object(Path, "read_bytes", read_bytes):
            observed = self.compare()
        self.assertEqual(observed["unreadable.py"].status, "read_error")
        self.assertEqual(
            observed["unreadable.py"].error_message, "fixture read failure"
        )

    def test_rejects_stale_source_after_capture(self):
        changed = self.root / "example.py"
        changed.write_text("import os\n")
        require_stable = realization_graph_cli._require_stable

        def recheck(*args, **kwargs):
            changed.write_text("import pathlib\n")
            return require_stable(*args, **kwargs)

        with (
            patch.object(realization_graph_cli, "_require_stable", recheck),
            self.assertRaises(realization_graph_cli._ChangedInputs) as failure,
        ):
            realization_graph_cli._build(
                {"root": str(self.root), "config": {}}
            )
        self.assertEqual(
            failure.exception.details["sources"]["path"], changed.name
        )
