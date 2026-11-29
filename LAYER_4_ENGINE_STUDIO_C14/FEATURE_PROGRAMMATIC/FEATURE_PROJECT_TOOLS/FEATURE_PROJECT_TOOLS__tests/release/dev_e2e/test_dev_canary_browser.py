"""Checks for host browser execution and explicit resume."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.release_image.dev_e2e.dev_e2e__shared import (
    prepare_browser,
    run_browser,
)

browser = sys.modules[run_browser.__module__]


def report(*specs):
    return {"suites": [{"suites": [{"specs": list(specs)}]}], "errors": []}


def spec(identifier, status, attachments=()):
    return {
        "id": identifier,
        "tests": [
            {"status": status, "results": [{"attachments": attachments}]}
        ],
    }


class BrowserRunnerTests(unittest.TestCase):
    def test_prepare_builds_frontend(self):
        source = Path("/source")
        with patch.object(browser.subprocess, "run") as run:
            prepare_browser(source)
        run.assert_called_once_with(
            ("npm", "run", "build"), cwd=source / browser.FRONTEND, check=True
        )

    def test_resume_runs_unresolved_ids_and_preserves_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            prior = {
                "pass": {"status": "passed"},
                "fail": {"status": "failed"},
            }

            def execute(command, *, cwd, env, check):
                self.assertIn("--last-failed", command)
                self.assertEqual(
                    json.loads((output / "last-run.json").read_text())[
                        "failedTests"
                    ],
                    ["fail"],
                )
                self.assertEqual(env["WORKBENCH_E2E_URL"], "http://host/page")
                self.assertEqual(env["WORKBENCH_LIFECYCLE_E2E"], "1")
                (output / "report.json").write_text(
                    json.dumps(report(spec("fail", "expected")))
                )
                return subprocess.CompletedProcess(command, 0)

            with patch.object(browser.subprocess, "run", side_effect=execute):
                actual = run_browser(
                    Path("/source"), "http://host/page", output, prior
                )
            self.assertEqual(
                actual, {key: {"status": "passed"} for key in prior}
            )

    def test_failure_trace_and_missing_selected_case(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)

            def execute(command, **kwargs):
                trace = {"name": "trace", "path": "/trace.zip"}
                (output / "report.json").write_text(
                    json.dumps(report(spec("one", "unexpected", [trace])))
                )
                return subprocess.CompletedProcess(command, 1)

            with patch.object(browser.subprocess, "run", side_effect=execute):
                actual = run_browser(Path("/source"), "url", output, {})
                self.assertEqual(
                    actual["one"], {"status": "failed", "detail": "/trace.zip"}
                )
                with self.assertRaisesRegex(RuntimeError, "every unresolved"):
                    run_browser(
                        Path("/source"),
                        "url",
                        output,
                        {"other": {"status": "blocked"}},
                    )


if __name__ == "__main__":
    unittest.main()
