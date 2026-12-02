"""Exercise Test Gate's packaged-canary entry point."""

import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from LAYER_1_TEST_GATES_C96 import gate_suite as suite
from LAYER_1_TEST_GATES_C96.suite_runner import (
    suite_runner__shared as dispatch,
)


class CanaryCLITests(unittest.TestCase):
    def test_dev_canary_requires_shared_project_evidence(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        argv = [
            "suite",
            "--phase",
            "dev-canary",
            "--project-root",
            str(root),
            "--run-id",
            "session-1",
            "--canary-selection",
            "{}",
        ]
        for evidence, expected in (({}, 1), ({"status": "passed"}, 0)):
            with (
                self.subTest(evidence=evidence),
                patch.object(sys, "argv", argv),
                patch("sys.stdout", io.StringIO()),
                patch("sys.stderr", io.StringIO()),
                patch.object(dispatch, "run_studio_canary") as driver,
            ):

                def reply(request, report):
                    self.assertEqual(request["operation"], "dev-canary")
                    report["shared_projects"] = evidence
                    return 0

                driver.side_effect = reply
                self.assertEqual(expected, suite.main())
                driver.assert_called_once()

    def test_cli_reports_endpoint_and_rejects_missing_arguments(self):
        image = "sha256:" + "c" * 64
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        argv = [
            "suite",
            "--phase",
            "image",
            "--candidate-image",
            image,
            "--project-root",
            str(root),
            "--canary-package",
            "/tmp/package",
            "--run-id",
            "session-1",
            "--canary-selection",
            "{}",
        ]
        output = io.StringIO()
        order = []
        with (
            patch.object(sys, "argv", argv),
            patch("sys.stdout", output),
            patch("sys.stderr", new_callable=io.StringIO),
            patch.object(
                suite,
                "run_full_suite",
                side_effect=lambda *a, **k: order.append("suite") or 0,
            ) as run,
            patch.object(
                dispatch,
                "run_studio_canary",
                side_effect=lambda request, report: (
                    order.append("canary")
                    or report.update(
                        canary_endpoint="http://127.0.0.1:54321/anechoic/mcp"
                    )
                    or 0
                ),
            ) as canary,
        ):
            self.assertEqual(0, suite.main())
        self._assert_cli_success(root, image, output, order, run, canary)
        self._assert_cli_failures(argv, root)

    def _assert_cli_success(self, root, image, output, order, run, canary):
        self.assertEqual(["suite", "canary"], order)
        self.assertEqual("image", run.call_args.kwargs["phase"])
        self.assertEqual(image, run.call_args.kwargs["candidate_image"])
        canary.assert_called_once()
        self.assertEqual(
            "ANECHOIC_CANARY_ENDPOINT http://127.0.0.1:54321/anechoic/mcp\n",
            output.getvalue(),
        )
        (report,) = (root / ".anechoic_tmp/test_reports").glob("*.json")
        payload = json.loads(report.read_text())
        self.assertEqual("passed", payload["status"])
        self.assertEqual(
            "http://127.0.0.1:54321/anechoic/mcp", payload["canary_endpoint"]
        )

    def _assert_cli_failures(self, argv, root):
        with (
            patch.object(sys, "argv", argv),
            patch.object(suite, "run_full_suite", return_value=1),
            patch("sys.stderr", new_callable=io.StringIO),
            patch.object(dispatch, "run_studio_canary") as canary,
        ):
            self.assertEqual(1, suite.main())
            canary.assert_not_called()
        with (
            patch.object(
                sys,
                "argv",
                ["suite", "--phase", "image", "--project-root", str(root)],
            ),
            patch("sys.stderr", io.StringIO()),
        ):
            self.assertEqual(1, suite.main())
