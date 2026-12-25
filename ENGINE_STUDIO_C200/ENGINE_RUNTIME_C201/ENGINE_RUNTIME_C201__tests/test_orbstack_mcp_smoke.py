"""Transport controls for the Studio release MCP smoke harness."""

import csv
import json
import tempfile
from pathlib import Path
from typing import ClassVar
from unittest import TestCase
from unittest.mock import patch

import httpx

from . import orbstack_mcp_smoke as smoke


class RecordingClient:
    instances: ClassVar[list["RecordingClient"]] = []

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.posts = []
        type(self).instances.append(self)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def post(self, *args, **kwargs):
        self.posts.append((args, kwargs))
        method = kwargs["json"]["method"]
        response = {"result": {}}
        headers = None
        if method == "initialize":
            response = {
                "result": {
                    "serverInfo": {"name": "ANECHOIC Studio"},
                    "protocolVersion": "2025-03-26",
                }
            }
            headers = {"Mcp-Session-Id": "session"}
        elif method == "resources/read":
            response = {
                "result": {"contents": [{"text": json.dumps({"ready": True})}]}
            }
        elif method == "tools/list":
            response = {
                "result": {
                    "tools": [{"name": name} for name in smoke.REQUIRED_TOOLS]
                }
            }
        elif (
            method == "tools/call"
            and kwargs["json"]["params"]["name"] == "query_run"
        ):
            response = {
                "result": {
                    "structuredContent": {
                        "rows": [["basis"]],
                        "column_count": 1,
                        "query_id": "query",
                        "has_more": False,
                    }
                }
            }
        return httpx.Response(
            202 if method == "notifications/initialized" else 200,
            json=response,
            headers=headers,
            request=httpx.Request("POST", "http://studio.test/mcp"),
        )


class OrbStackMcpSmokeTransportTests(TestCase):
    def test_disposable_csv_control_requires_utf8_exact_file_only_reply(self):
        """Control for the future generated CSV row, not plan acceptance."""
        columns = ["name", "note"]
        rows = [["Renée", "東京"], ["plain", ""]]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve(strict=True)
            relative = ".anechoic_tmp/query_results/confirmed.csv"
            path = root / relative
            path.parent.mkdir(parents=True)
            with path.open("w", encoding="utf-8", newline="") as stream:
                csv.writer(stream, lineterminator="\r\n").writerows([columns, *rows])
            checked, raw = smoke._checked_csv_file(
                root,
                {"result_file": {"path": relative, "format": "csv"}},
                columns,
                rows,
            )
            self.assertEqual(checked, path)
            self.assertIn("東京".encode(), raw)
            with self.assertRaisesRegex(RuntimeError, "inline or extra"):
                smoke._checked_csv_file(
                    root,
                    {
                        "result_file": {"path": relative, "format": "csv"},
                        "rows": rows,
                    },
                    columns,
                    rows,
                )

    def test_tool_effects_require_a_generated_plan_before_docker_access(self):
        with self.assertRaisesRegex(ValueError, "validated generated Stage 1 plan"):
            smoke.check(
                "must-not-be-inspected",
                "http://studio.test",
                require_tools=True,
            )

    def test_effect_reads_have_no_deadline_and_writes_are_not_retried(self):
        RecordingClient.instances.clear()
        project = {
            "root": "/project",
            "instance": "instance",
            "token": "token",
            "staging_commit": "staged",
            "projection_commit": "projected",
            "model_basis": "basis",
        }

        def effect(request):
            request(
                "tools/call",
                number=10,
                params={"name": smoke.STATUS, "arguments": {}},
            )
            request(
                "tools/call",
                number=11,
                read_budget=17.0,
                params={"name": "query_run", "arguments": {}},
            )

        with patch.object(smoke.httpx, "Client", RecordingClient):
            smoke.check_session(
                project, "http://studio.test", check_local_effects=effect
            )

        (client,) = RecordingClient.instances
        timeout = client.kwargs["timeout"]
        self.assertEqual(
            (timeout.connect, timeout.read, timeout.write, timeout.pool),
            (5.0, None, 5.0, 5.0),
        )
        effects = [
            kwargs
            for _, kwargs in client.posts
            if kwargs["json"]["method"] == "tools/call"
        ]
        writes = [
            call
            for call in effects
            if call["json"]["params"]["name"] == smoke.STATUS
        ]
        poll_reads = [call for call in effects if call.get("timeout") == 17.0]
        self.assertEqual(len(writes), 1)
        self.assertNotIn("timeout", writes[0])
        self.assertEqual(len(poll_reads), 1)
        self.assertEqual(poll_reads[0]["json"]["params"]["name"], "query_run")
