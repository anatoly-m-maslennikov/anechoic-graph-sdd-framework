"""Check the Current HTTP response contract at the MCP boundary."""

import json
from pathlib import Path
import subprocess
import sys
import unittest

from jsonschema import Draft202012Validator
from mcp import types

from ...transport_support.transport_support__shared import (
    SharedGatewayRefusal,
    _raise_fault,
    valid_tool_response,
)
from ...FEATURE_MCP__shared import (
    ToolProtocolError,
    take_caller_context,
)


def _response_contract(operation, status):
    return operation["responses"][status]["content"]["application/json"]


class ToolHttpContractTest(unittest.TestCase):
    def setUp(self):
        engine = Path(__file__).resolve().parents[5]
        registry = (
            engine
            / "FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE"
            / "FEATURE_IWE_CONSOLE_BACKEND/tool_registry.json"
        )
        document = subprocess.check_output(
            [
                sys.executable,
                "-B",
                "-m",
                "FEATURE_PROGRAMMATIC.API_BACKEND_C116.openapi",
                "--registry",
                str(registry),
                "--version-file",
                str(engine.parent / "version.toml"),
            ],
            cwd=engine,
        )
        paths = json.loads(document)["paths"]
        self.assertEqual({"/"}, set(paths))
        self.operations = paths["/"]
        self.post = self.operations["post"]
        self.request_body = self.post["requestBody"]
        self.request_schema = self.request_body["content"]["application/json"][
            "schema"
        ]

    def test_catalog_example_matches_mcp_catalog(self):
        contract = _response_contract(self.operations["get"], "200")
        catalog = contract["example"]
        Draft202012Validator(contract["schema"]).validate(catalog)
        tools = types.ListToolsResult.model_validate(catalog["result"]).tools
        self.assertTrue(tools)
        self.assertEqual(len(tools), len({tool.name for tool in tools}))
        for tool in tools:
            with self.subTest(tool=tool.name):
                Draft202012Validator.check_schema(tool.input_schema)
                self.assertIn("project_root", tool.input_schema["required"])

    def test_invocation_envelope_matches_mcp_routing(self):
        arguments, caller = take_caller_context(
            {
                "project_root": "/project",
                "sql": "SELECT 42",
                "caller_context": {"session_id": "caller"},
            }
        )
        payload = {
            "name": "query_run",
            "arguments": arguments,
            "session_id": caller.session_id,
            "public_base_url": "http://mcp.example/",
        }
        self.assertTrue(self.request_body["required"])
        self.assertCountEqual(self.request_schema["required"], payload)
        validator = Draft202012Validator(self.request_schema)
        validator.validate(payload)
        validator.validate(
            payload | {"session_id": None, "public_base_url": None}
        )
        self.assertFalse(validator.is_valid(payload | {"session_id": " "}))
        self.assertFalse(
            validator.is_valid(payload | {"instance_id": "a" * 64})
        )

        header = next(
            item
            for item in self.post["parameters"]
            if item["name"] == "X-Anechoic-Project-Instance"
        )
        self.assertEqual(header["in"], "header")
        instance = Draft202012Validator(header["schema"])
        instance.validate("a" * 64)
        self.assertFalse(instance.is_valid("b" * 63))
        self.assertFalse(instance.is_valid("x" * 64))

    def test_replies_match_mcp_decoding(self):
        project = {"prefix": "AN", "instance_id": "a" * 64}
        ok = Draft202012Validator(
            _response_contract(self.post, "200")["schema"]
        )
        result = {"value": {"rows": [[42]]}, "text": None}
        ok.validate({"result": result, "project": project})
        self.assertTrue(valid_tool_response(result))
        self.assertFalse(ok.is_valid({"result": result}))

        tool_result = {"outcome": "failed", "diagnostics": ["query failed"]}
        tool_fault = {
            "error": {
                "code": "query_error",
                "message": "query failed",
                "scope": "tool",
                "tool_result": tool_result,
            },
            "project": project,
        }
        ok.validate(tool_fault)
        with self.assertRaises(ToolProtocolError) as caught:
            _raise_fault(tool_fault)
        self.assertEqual(caught.exception.tool_result, tool_result)

        project_fault = {
            "error": {
                "code": "shared_gateway_failure",
                "message": "Backend unavailable",
                "scope": "project",
            },
            "project": None,
        }
        unavailable = _response_contract(self.post, "503")["schema"]
        Draft202012Validator(unavailable).validate(project_fault)
        with self.assertRaises(SharedGatewayRefusal) as caught:
            _raise_fault(project_fault)
        self.assertEqual(caught.exception.code, "shared_gateway_failure")
