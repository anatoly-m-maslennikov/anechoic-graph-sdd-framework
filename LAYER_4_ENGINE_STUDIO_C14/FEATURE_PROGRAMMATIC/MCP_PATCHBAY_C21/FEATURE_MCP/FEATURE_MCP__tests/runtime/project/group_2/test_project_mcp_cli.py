"""Public command output/exit gates; no Docker or workflow dispatch."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.project.project__shared import (
    Launcher,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.docker__shared import (
    Runtime,
    runtime_main,
)

APP = Path(__file__).resolve().parents[4]


class ProjectMcpCommandTests(unittest.TestCase):
    def invoke(self, result, *options):
        output = io.StringIO()
        with (
            patch.object(
                sys,
                "argv",
                [
                    "runtime.py",
                    "--project-root",
                    "/project",
                    "project-mcp",
                    *options,
                ],
            ),
            patch.object(Launcher, "launch", return_value=result) as launch,
            patch.object(
                Runtime,
                "__init__",
                side_effect=AssertionError("legacy worker must not start"),
            ),
            patch.dict(os.environ, {}, clear=True),
            redirect_stdout(output),
        ):
            code = runtime_main()
        return code, output.getvalue(), launch

    def test_json_ready_and_url_ready_outputs(self):
        result = {
            "disposition": "started",
            "condition": "READY_STARTED",
            "readiness": True,
            "url": "http://127.0.0.1:8099/anechoic/mcp",
        }
        code, output, launch = self.invoke(result)
        self.assertEqual(0, code)
        self.assertEqual(result, json.loads(output))
        self.assertEqual(Path("/project"), launch.call_args.args[0])
        self.assertIsNone(launch.call_args.args[1])
        self.assertIsNone(launch.call_args.kwargs["timeout"])
        self.assertIsNone(launch.call_args.kwargs["build_timeout"])
        code, output, _ = self.invoke(result, "--output", "url")
        self.assertEqual(0, code)
        self.assertEqual(result["url"], output.strip())

    def test_each_failure_stays_json_nonzero_even_in_url_mode(self):
        for disposition, condition in [
            ("refused", "PROJECT_SELECTION_REFUSED"),
            ("failed", "BUILD_FAILED"),
            ("busy", "PROJECT_LOCK_BUSY"),
            ("failed", "READINESS_FAILED"),
        ]:
            with self.subTest(condition=condition):
                result = {
                    "disposition": disposition,
                    "condition": condition,
                    "readiness": False,
                }
                code, output, _ = self.invoke(
                    result, "--output", "url", "--no-build"
                )
                self.assertEqual(1, code)
                self.assertEqual(result, json.loads(output))
                self.assertNotIn("url", json.loads(output))

    def test_source_root_build_switch_and_time_bounds_forward_exactly(self):
        result = {
            "disposition": "failed",
            "condition": "IMAGE_INPUT_UNAVAILABLE",
            "readiness": False,
        }
        _, _, launch = self.invoke(
            result,
            "--source-root",
            "/source",
            "--no-build",
            "--startup-timeout",
            "20",
            "--build-timeout",
            "120",
        )
        self.assertEqual(
            Path("/source"), launch.call_args.kwargs["source_root"]
        )
        self.assertFalse(launch.call_args.kwargs["build_if_missing"])
        self.assertEqual(20, launch.call_args.kwargs["timeout"])
        self.assertEqual(120, launch.call_args.kwargs["build_timeout"])

    def test_explicit_port_is_forwarded_as_a_project_settings_equality_assertion(
        self,
    ):
        result = {
            "disposition": "started",
            "condition": "READY_STARTED",
            "readiness": True,
            "url": "http://127.0.0.1:8123/anechoic/mcp",
        }
        code, output, launch = self.invoke(result, "--port", "8123")
        self.assertEqual(0, code)
        self.assertEqual(result, json.loads(output))
        self.assertEqual(8123, launch.call_args.kwargs["port"])

    def test_port_parser_refuses_noninteger_and_out_of_range_values_before_launch(
        self,
    ):
        for value in ("not-a-port", "0", "65536"):
            with (
                self.subTest(value=value),
                patch.object(
                    sys,
                    "argv",
                    [
                        "runtime.py",
                        "--project-root",
                        "/project",
                        "project-mcp",
                        "--port",
                        value,
                    ],
                ),
                patch.object(Launcher, "launch") as launch,
                patch.dict(os.environ, {}, clear=True),
                redirect_stdout(io.StringIO()),
                redirect_stderr(io.StringIO()),
            ):
                with self.assertRaises(SystemExit) as exit_code:
                    runtime_main()
            self.assertEqual(2, exit_code.exception.code)
            launch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
