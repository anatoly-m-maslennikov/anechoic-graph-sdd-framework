"""Check storage import reporting through the C61 process entry."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase


_MODULE = (
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
    "FEATURE_IMPORT_GRAPH_C61.stg_projection__pub"
)
_PREFIX = "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/"


class StorageImportTests(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.request = {
            "operation": "lint",
            "control_root": str(self.root),
            "structure": json.dumps(
                {
                    "model_sha256": "model",
                    "project": {"ref": "project", "sha256": "source"},
                    "components": {},
                    "packages": {},
                }
            ),
            "config": {"python_roots": ["."]},
            "import_component": None,
            "check_state": False,
            "require_state": False,
        }

    def write_source(self, path, content):
        file = self.root / _PREFIX / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content)

    def run_lint(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", _MODULE, str(self.root)],
            input=json.dumps(self.request) + "\n",
            text=True,
            capture_output=True,
            check=True,
        )
        return json.loads(result.stdout), result.stderr

    def test_absent_policy_preserves_lint_response(self):
        self.write_source("app.py", "import duckdb\n")
        response, stderr = self.run_lint()
        self.assertEqual([0, []], response["result"])
        self.assertNotIn("storage imports:", stderr)

    def test_allowed_owners_and_lookalike_path(self):
        self.write_source("io/loader.py", "import shutil\nimport duckdb\n")
        self.write_source("io_extra/file.py", "import glob\nimport sqlite3\n")
        self.request["storage_import_owners"] = {
            "filesystem": [_PREFIX + "io"],
            "database": [_PREFIX + "io/loader.py"],
        }
        response, stderr = self.run_lint()
        self.assertEqual([0, [], 1], response["result"])
        self.assertIn(
            "io_extra/file.py:1:1: storage import filesystem", stderr
        )
        self.assertIn("io_extra/file.py:2:1: storage import database", stderr)
        self.assertNotIn("io/loader.py:", stderr)
        self.assertIn("storage imports: 2 findings", stderr)

    def test_import_aliases_and_pure_names(self):
        self.write_source(
            "main.py",
            "import duckdb as database\n"
            "from pathlib import Path as FilePath, PurePath\n"
            "from io import StringIO\n"
            "from os import environ, read as read_fd\n"
            "import os, pathlib, io, subprocess\n",
        )
        self.request["storage_import_owners"] = {
            "filesystem": [],
            "database": [],
        }
        response, stderr = self.run_lint()
        self.assertEqual([0, [], 1], response["result"])
        self.assertIn("main.py:1:1: storage import database", stderr)
        self.assertIn(
            "main.py:2:1: storage import filesystem: pathlib.Path", stderr
        )
        self.assertIn(
            "main.py:4:1: storage import filesystem: os.read", stderr
        )
        self.assertIn("storage imports: 3 findings", stderr)
        self.assertNotIn("PurePath", stderr)
        self.assertNotIn("StringIO", stderr)
        self.assertNotIn("environ", stderr)

    def test_malformed_owners_are_rejected(self):
        for value in (
            None,
            {},
            {"filesystem": "path", "database": []},
            {"filesystem": [], "database": [1]},
            {"filesystem": ["a/../b"], "database": []},
            {"filesystem": [], "database": [], "extra": []},
        ):
            with self.subTest(value=value):
                self.request["storage_import_owners"] = value
                response, _ = self.run_lint()
                self.assertIn("error", response)
                self.assertNotIn("result", response)
