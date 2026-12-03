"""Test the timeout policy's Python syntax checks."""

import ast
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from LAYER_1_TEST_GATES_C96.source_inventory import source_timeouts
from LAYER_1_TEST_GATES_C96.source_inventory.\
    source_timeouts import _violations  # fmt: skip


class SourceTimeoutTests(unittest.TestCase):
    def test_scans_tests_helpers_and_all_project_python(self):
        paths = [
            Path("other/test_worker.py"),
            Path("pkg/MODULE__tests/helper.py"),
            Path("FEATURE_PROJECT_TOOLS/source_inventory/helper.py"),
            Path("elsewhere/_timeout_settings.py"),
            source_timeouts._SETTINGS_DEFINITIONS,
        ]
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            for path in paths:
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("worker.join(3)\n", encoding="utf-8")
            with patch.object(
                source_timeouts.sources, "source_paths", return_value=paths
            ) as inventory:
                findings = source_timeouts.findings(root)
            inventory.assert_called_once_with(root, {".py"}, roots=(".",))
            self.assertEqual(len(findings), 5)
            for path in paths:
                self.assertTrue(any(str(path) in item for item in findings))

    def test_settings_defaults_do_not_exempt_executable_code(self):
        source = """class ContainerStartupSettings:
    startup_timeout_seconds: int = 420
def work():
    worker.join(3)
"""
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            path = source_timeouts._SETTINGS_DEFINITIONS
            target = root / path
            target.parent.mkdir(parents=True)
            target.write_text(source, encoding="utf-8")
            with patch.object(
                source_timeouts.sources, "source_paths", return_value=[path]
            ):
                findings = source_timeouts.findings(root)
            self.assertEqual(len(findings), 1)
            self.assertIn(":4:", findings[0])

    def test_rejects_literal_defaults_arguments_and_deadlines(self):
        source = """from asyncio import wait_for as await_job
import subprocess
import time

def run(timeout=30):
    subprocess.run(["tool"], timeout=30)
    await_job(job, 3 * 10)
    deadline = time.monotonic() + 1
    worker.join(1)
    limits = {"timeout_seconds": 5}
    parser.add_argument("--build-timeout", default=600)
"""
        findings = [
            value.lineno for value, _ in _violations(ast.parse(source))
        ]
        self.assertEqual(sorted(findings), [5, 6, 7, 8, 9, 10, 11])

    def test_accepts_seed_limits_and_non_timeout_numbers(self):
        source = """from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout
subprocess.run(["tool"], timeout=runtime_timeout("work"))
wait = runtime_timeout("request")
await_job(job, timeout=wait)
watcher.changes(timeout=0.1)
worker.join(runtime_timeout("shutdown"))
parser.add_argument("--build-timeout", type=float)
assert count < 30
"""
        self.assertEqual(list(_violations(ast.parse(source))), [])
