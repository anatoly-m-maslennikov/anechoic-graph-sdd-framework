"""HTTP MCP compose/lifecycle boundary tests; no Docker daemon is invoked."""

import os
from pathlib import Path
import tempfile
import unittest

import httpx2
from unittest.mock import Mock, patch

APP = Path(__file__).resolve().parents[4]
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.docker__shared import (  # noqa: E402
    Runtime,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.paths.paths__shared import (  # noqa: E402
    HEALTH_PATH,
    MCP_PATH,
)  # noqa: E402
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.FEATURE_MCP__shared import (  # noqa: E402
    BackendClient,
    ToolProtocolError,
)

IMAGE = "sha256:" + "a" * 64


class BackendStartupBudgetTests(unittest.TestCase):
    def test_tool_client_preserves_non_success_error_envelope(self):
        client = BackendClient(None, None, None)
        for code in ("tool_input_invalid", "internal"):
            with self.subTest(code=code):
                failure = {"outcome": "failed", "diagnostics": [code]}
                fault = {
                    "error": {
                        "code": code,
                        "message": code,
                        "tool_result": failure,
                    }
                }
                response = httpx2.Response(400, json=fault)
                with self.assertRaises(ToolProtocolError) as caught:
                    client._tool_response(response)
                self.assertEqual(code, caught.exception.code)
                self.assertEqual(failure, caught.exception.tool_result)

    def test_start_waits_for_managed_backend_and_fails_on_exit(self):
        process = Mock(pid=42)
        process.poll.return_value = None
        client = BackendClient(None, process, None)
        with patch.object(
            client, "_probe_state", side_effect=["pending", "ready"]
        ) as probe:
            client.start()
        self.assertEqual(2, probe.call_count)
        process.poll.return_value = 1
        with self.assertRaisesRegex(RuntimeError, "Backend did not start"):
            client.start()


class MCPHTTPRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temporary = (
            APP.parents[2] / ".anechoic_tmp/tests/mcp-http-runtime"
        )
        self.temporary.mkdir(parents=True, exist_ok=True)

    def root(self):
        directory = tempfile.TemporaryDirectory(
            dir=self.temporary, ignore_cleanup_errors=True
        )
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / ".anechoic_anechoic").mkdir()
        (root / ".git").mkdir()
        return root

    @staticmethod
    def _published_status(
        port=8099, *, state="running", health="healthy", publishers=None
    ):
        if publishers is None:
            publishers = [
                {
                    "Protocol": "tcp",
                    "TargetPort": 8092,
                    "PublishedPort": port,
                    "URL": "127.0.0.1",
                }
            ]
        return {
            "services": [
                {
                    "Service": "mcp-http",
                    "State": state,
                    "Health": health,
                    "Publishers": publishers,
                }
            ]
        }

    def test_explicit_port_is_required_without_a_token_or_agent_auth(self):
        runtime = Runtime(self.root(), image=IMAGE)
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "ANECHOIC_MCP_HTTP_PORT"):
                runtime.mcp_http_start()
        with patch.dict(
            os.environ, {"ANECHOIC_MCP_HTTP_PORT": "8099"}, clear=True
        ):
            with (
                patch.object(runtime, "call", return_value="") as call,
                patch.object(
                    runtime,
                    "mcp_http_status",
                    return_value=self._published_status(),
                ),
            ):
                result = runtime.mcp_http_start()
        self.assertEqual(f"http://127.0.0.1:8099{MCP_PATH}", result["url"])
        self.assertIn("mcp-http", call.call_args.args)
        self.assertTrue(call.call_args.kwargs["http"])

    def test_start_waits_for_docker_readiness_without_compose_deadline(self):
        runtime = Runtime(self.root(), image=IMAGE)
        ready = self._published_status()
        pending = self._published_status()
        pending["services"][0]["Health"] = "unhealthy"
        with (
            patch.dict(
                os.environ, {"ANECHOIC_MCP_HTTP_PORT": "8099"}, clear=True
            ),
            patch.object(runtime, "call", return_value="") as call,
            patch.object(
                runtime,
                "mcp_http_status",
                side_effect=[pending, ready],
            ) as status,
        ):
            runtime.mcp_http_start()

        self.assertNotIn("--wait-timeout", call.call_args.args)
        self.assertEqual(2, status.call_count)

    def _publisher_cases(self):
        cases = {
            "missing": self._published_status(publishers=[]),
            "wrong-port": self._published_status(port=8100),
            "wildcard": self._published_status(
                publishers=[
                    {
                        "Protocol": "tcp",
                        "TargetPort": 8092,
                        "PublishedPort": 8099,
                        "URL": "0.0.0.0",
                    }
                ]
            ),
            "exited": {
                "services": [
                    self._published_status()["services"][0]
                    | {"State": "exited"}
                ]
            },
            "multiple-publishers": self._published_status(
                publishers=[
                    {
                        "Protocol": "tcp",
                        "TargetPort": 8092,
                        "PublishedPort": 8099,
                        "URL": "127.0.0.1",
                    },
                    {
                        "Protocol": "tcp",
                        "TargetPort": 8092,
                        "PublishedPort": 8100,
                        "URL": "127.0.0.1",
                    },
                ]
            ),
            "multiple-services": {
                "services": self._published_status()["services"] * 2
            },
        }
        return cases

    def test_start_requires_exact_loopback_publisher_admission(self):
        cases = self._publisher_cases()
        for name, status in cases.items():
            with (
                self.subTest(name=name),
                patch.dict(
                    os.environ, {"ANECHOIC_MCP_HTTP_PORT": "8099"}, clear=True
                ),
            ):
                runtime = Runtime(self.root(), image=IMAGE)
                with (
                    patch.object(runtime, "call", return_value=""),
                    patch.object(
                        runtime, "mcp_http_status", return_value=status
                    ),
                ):
                    with self.assertRaisesRegex(
                        RuntimeError,
                        "HTTP MCP published listener admission failed",
                    ):
                        runtime.mcp_http_start()

    def test_overlay_is_loopback_only_and_has_no_agent_or_socket(self):
        text = (APP / "docker/mcp-http.compose.yaml").read_text()
        self.assertIn("127.0.0.1:${ANECHOIC_MCP_HTTP_PORT", text)
        self.assertNotIn("ANECHOIC_MCP_HTTP_SECRET_TOKEN", text)
        self.assertNotIn("/var/run/docker.sock", text)
        self.assertNotIn("agent_auth", text)
        self.assertIn("no-new-privileges:true", text)
        self.assertIn(f"http://127.0.0.1:8092{HEALTH_PATH}", text)


if __name__ == "__main__":
    unittest.main()
