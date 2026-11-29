"""Resource-registry checks for the native Workbench MCP App."""

from __future__ import annotations

import asyncio
from pathlib import Path
import unittest
from unittest.mock import patch

from mcp import MCPError, types


EXTENSION = Path(__file__).resolve().parents[1]
APPS = EXTENSION.parents[1]

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_CODEX_EXTENSION import (  # noqa: E402
    FEATURE_CODEX_EXTENSION__shared as shared,
)


class MCPAppProbeTests(unittest.TestCase):
    def test_registry_lists_probe_and_workbench_resources(self) -> None:
        resources = asyncio.run(shared.list_resources(None, None)).resources

        self.assertEqual(
            [
                "ui://anechoic/iwe-console-compatibility-v2.html",
                "ui://anechoic/iwe-console.html",
            ],
            [resource.uri for resource in resources],
        )
        self.assertTrue(
            all(
                resource.mime_type == "text/html;profile=mcp-app"
                for resource in resources
            )
        )

    def test_read_workbench_uses_built_resource(self) -> None:
        with patch.object(
            Path, "read_text", return_value="<html>built workbench</html>"
        ):
            result = asyncio.run(
                shared.read_resource(
                    None,
                    types.ReadResourceRequestParams(
                        uri="ui://anechoic/workbench.html"
                    ),
                )
            )

        self.assertEqual(
            "ui://anechoic/workbench.html", result.contents[0].uri
        )
        self.assertEqual(
            "text/html;profile=mcp-app", result.contents[0].mime_type
        )
        self.assertEqual(
            "<html>built workbench</html>", result.contents[0].text
        )

    def test_missing_workbench_resource_is_an_mcp_error(self) -> None:
        with patch.object(Path, "read_text", side_effect=FileNotFoundError):
            with self.assertRaises(MCPError):
                asyncio.run(
                    shared.read_resource(
                        None,
                        types.ReadResourceRequestParams(
                            uri="ui://anechoic/workbench.html"
                        ),
                    )
                )

    def test_probe_contract_is_retained(self) -> None:
        self.assertEqual(
            (
                "iwe_console_ui_probe",
                "iwe_console_ui_ping",
                "workbench_ui_probe",
                "workbench_ui_ping",
            ),
            tuple(tool.name for tool in shared.tools()),
        )
        self.assertEqual(
            shared.call("workbench_ui_probe"),
            shared.call("iwe_console_ui_probe"),
        )
        self.assertEqual(
            shared.call("workbench_ui_ping"),
            shared.call("iwe_console_ui_ping"),
        )
        with patch.object(
            Path, "read_text", return_value="<html>probe</html>"
        ):
            for uri in (
                "ui://anechoic/iwe-console-compatibility-v2.html",
                "ui://anechoic/workbench-compatibility-v2.html",
            ):
                resource = asyncio.run(
                    shared.read_resource(
                        None, types.ReadResourceRequestParams(uri=uri)
                    )
                )
                self.assertEqual(uri, resource.contents[0].uri)
        self.assertEqual(
            {"message": "ANECHOIC MCP App resource loaded"},
            shared.call("workbench_ui_probe"),
        )
        self.assertEqual(
            {"message": "Tool bridge passed"}, shared.call("workbench_ui_ping")
        )

    def test_shared_interface_refuses_unknown_resource_and_tool(self) -> None:
        with self.assertRaises(MCPError) as raised:
            asyncio.run(
                shared.read_resource(
                    None,
                    types.ReadResourceRequestParams(
                        uri="ui://anechoic/unknown.html"
                    ),
                )
            )
        self.assertEqual(-32002, raised.exception.error.code)
        self.assertEqual("Unknown UI resource", raised.exception.error.message)

        with self.assertRaisesRegex(ValueError, "Unknown UI probe tool"):
            shared.call("unknown_tool")


if __name__ == "__main__":
    unittest.main()
