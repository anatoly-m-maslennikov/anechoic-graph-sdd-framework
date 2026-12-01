"""Check the opt-in native bridge against the Python source contract."""

import os
import subprocess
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

    def test_private_scratch_ignores_project_temp_settings(self):
        (self.root / "main.py").write_text("import pathlib\n")
        ambient = self.root / "temp"
        ambient.mkdir()
        run = subprocess.run
        destinations = []

        def capture_worker(argv, **kwargs):
            output = Path(argv[2]).resolve()
            self.assertFalse(output.is_relative_to(self.root))
            self.assertEqual([], list(ambient.iterdir()))
            self.assertEqual(0, output.parent.stat().st_mode & 0o077)
            for variable in ("TMPDIR", "TEMP", "TMP"):
                self.assertEqual(str(output.parent), kwargs["env"][variable])
            destinations.append(output)
            return run(argv, **kwargs)

        with (
            patch.dict(os.environ, {"TMPDIR": str(ambient)}),
            patch("tempfile.tempdir", str(ambient)),
            patch("subprocess.run", side_effect=capture_worker),
        ):
            captured = source.capture(self.root, None)
        self.assertEqual("parsed", captured["main.py"].status)
        self.assertEqual(1, len(destinations))
        self.assertFalse(destinations[0].parent.exists())
        self.assertEqual([], list(ambient.iterdir()))

    def test_project_overlapping_runtime_scratch_is_refused(self):
        path = self.root / "main.py"
        path.write_text("import pathlib\n")
        with (
            patch.object(
                source, "_discover", return_value=[(path.name, path, "python")]
            ),
            patch("tempfile.mkdtemp") as create_scratch,
            self.assertRaisesRegex(ValueError, "scratch must stay outside"),
        ):
            source.capture(Path("/tmp"), None)
        create_scratch.assert_not_called()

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
