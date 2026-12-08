"""Check the Test Suite launcher report contract on a disposable Project."""

from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from LAYER_1_TEST_GATES_C96.gate_suite import (
    CODE_ROOTS,
    static_checks,
)


_TOOLS = Path(__file__).resolve().parents[2]
_ROOT = _TOOLS.parents[1]
_ENGINE = Path("LAYER_4_ENGINE_STUDIO_C14")
_SETTINGS = static_checks.static_check_settings._PATH


class TestRunReportTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        for path in CODE_ROOTS:
            (self.root / path).mkdir(parents=True, exist_ok=True)
        subprocess.run(("git", "init", "--quiet"), cwd=self.root, check=True)
        self.settings = (_ROOT / _SETTINGS).read_text()
        for mode in ("warning", "error"):
            self.settings = self.settings.replace(
                f'status = "{mode}"', 'status = "off"'
            )
        self.settings = self.settings.replace(
            'state_boundaries = "error"', 'state_boundaries = "off"'
        )

    def write(self, path, content):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    def launch(self, phase, expected_exit, *, report_root=None):
        env = os.environ.copy()
        if report_root is not None:
            env["ANECHOIC_TEST_RUN_ROOT"] = str(report_root)
        result = subprocess.run(
            (
                sys.executable,
                "-B",
                str(_TOOLS / "test_suite__pub.py"),
                "--project-root",
                str(self.root),
                "--phase",
                phase,
                "--verbose",
            ),
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(expected_exit, result.returncode, result.stderr)
        directory = (report_root or self.root) / ".anechoic_tmp/test_runs"
        (run,) = directory.iterdir()
        self.assertRegex(run.name, r"^\d\d-\d\d-\d\d_\d\d-\d\d-[a-z0-9_]+$")
        path = run / "overview.json"
        self.assertIn(f"Test run overview: {path}", result.stderr)
        overview = json.loads(path.read_text())
        started = datetime.fromisoformat(overview["started_at"])
        self.assertEqual(
            f"{started:%y-%m-%d_%H-%M}-{overview['run_id']}", run.name
        )
        self.assertEqual(phase, overview["group"])
        self.assertEqual(expected_exit, overview["exit_code"])
        return run, overview

    def test_passing_test_writes_green_overview_and_artifacts(self):
        self.write(
            _ENGINE / "example__tests/test_example.py",
            "import unittest\n"
            "class Example(unittest.TestCase):\n"
            "    def test_example(self):\n"
            "        print('test output')\n",
        )
        target = Path(self.enterContext(TemporaryDirectory())).resolve()
        run, overview = self.launch("unit", 0, report_root=target)
        self.assertFalse((self.root / ".anechoic_tmp/test_runs").exists())
        self.assertEqual(
            ("green", 1, 0, 0),
            (
                overview["result"],
                overview["tests_run"],
                overview["warnings"],
                overview["errors"],
            ),
        )
        module = json.loads((run / "unit/test_example.json").read_text())
        self.assertIn(module, overview["tests"])
        self.assertEqual(
            ("green", "error"), (module["result"], module["severity"])
        )
        self.assertIn(
            "test output", (run / "unit/test_example.log").read_text()
        )

    def test_default_failure_retains_full_evidence(self):
        self.write(
            _ENGINE / "example__tests/test_example.py",
            "import unittest\n"
            "class Example(unittest.TestCase):\n"
            "    def test_example(self):\n"
            "        print('verbose fixture output')\n"
            "        self.fail('full failure detail')\n",
        )
        result = subprocess.run(
            (
                sys.executable,
                "-B",
                str(_TOOLS / "test_suite__pub.py"),
                "--project-root",
                str(self.root),
                "--phase",
                "unit",
            ),
            env={
                key: value
                for key, value in os.environ.items()
                if key != "ANECHOIC_TEST_OUTPUT"
            },
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertEqual("", result.stdout)
        summary = json.loads(result.stderr)
        self.assertEqual(
            ("failed", 1), (summary["outcome"], summary["errors"])
        )
        self.assertEqual("inspect_evidence", summary["next_action"])
        self.assertEqual(1, len(summary["findings"]))
        failure = summary["findings"][0]["failure"]
        self.assertIn("test_example", failure["test"])
        self.assertEqual("AssertionError", failure["type"])
        self.assertEqual("full failure detail", failure["reason"])
        self.assertNotIn("verbose fixture output", result.stderr)
        self.assertIn("full failure detail", Path(summary["log"]).read_text())
        self.assertTrue(Path(summary["report"]).is_file())

    def test_warning_findings_write_yellow_overview(self):
        self.assert_timeout("warning", "yellow", 0, 1, 0)

    def test_error_findings_write_red_overview(self):
        self.assert_timeout("error", "red", 1, 0, 1)

    def test_invalid_gate_settings_fail_before_test_discovery(self):
        lines = [
            'functional_mode = "invalid"'
            if line.startswith("functional_mode ")
            else line
            for line in self.settings.splitlines()
            if not line.startswith("image-tests ")
        ]
        self.write(
            _SETTINGS,
            "\n".join(lines).replace(
                'suite_coverage = "default"', 'suite_coverage = "error"'
            ),
        )
        run, overview = self.launch("static", 1)
        self.assertEqual("red", overview["result"])
        log = (run / "tests/suite_coverage.log").read_text()
        self.assertIn("functional_mode must be full or fast", log)
        self.assertIn("expected one boolean switch for image-tests", log)
        self.assertNotIn("unknown setting storage_import_owners", log)

    def assert_timeout(self, severity, color, exit_code, warnings, errors):
        self.write(
            _SETTINGS,
            self.settings.replace(
                'timeouts = "default"', f'timeouts = "{severity}"'
            ),
        )
        self.write(
            _ENGINE / "FEATURE_PROGRAMMATIC/example.py",
            "import subprocess\nsubprocess.run(['true'], timeout=4)\n",
        )
        run, overview = self.launch("static", exit_code)
        self.assertEqual(
            (color, warnings, errors),
            (
                overview["result"],
                overview["warnings"],
                overview["errors"],
            ),
        )
        check = json.loads((run / "python_runtime/timeouts.json").read_text())
        self.assertIn(check, overview["checks"])
        self.assertEqual(
            (color, severity), (check["result"], check["severity"])
        )
        self.assertIn(
            "example.py", (run / "python_runtime/timeouts.log").read_text()
        )
