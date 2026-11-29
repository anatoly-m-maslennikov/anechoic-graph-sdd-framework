"""Focused shared-MCP routing checks; native behavior remains a fixture."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

MCP = Path(__file__).resolve().parents[1]
TOOLS = MCP.parents[1] / "FEATURE_PROGRAMMATIC" / "FEATURE_TOOLS"

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__shared import (  # noqa: E402
    load_host_runtime_config,
)
from mcp import types  # noqa: E402
from mcp.client._memory import InMemoryTransport  # noqa: E402
from mcp.client.session import ClientSession  # noqa: E402
from .test_native_startup import RuntimeSelectionTests  # noqa: E402
from .shared_backend_fixture import backend_gateway  # noqa: E402
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.project_tool_session import (  # noqa: E402
    ToolProtocolError,
)


def _tool(name="echo", field="request"):
    return types.Tool(
        name=name,
        inputSchema={
            "type": "object",
            "properties": {field: {"type": "string"}},
            "required": [field],
            "additionalProperties": False,
        },
        outputSchema={"type": "object"},
    )


class _Gateway:
    tools_by_root = {}
    blacklist_by_root = {}
    hold = None

    def __init__(self, root, *, selection):
        self.root, self.selection = Path(root), selection
        self.tool_blacklist = self.blacklist_by_root.get(
            str(root), frozenset()
        )
        self.ready = True
        self.tools = self.tools_by_root[str(root)]
        self.closed = False

    async def initialize(self):
        return None

    async def close(self):
        self.closed = True

    async def ensure_current(self):
        registry = getattr(self, "registry", None)
        if registry is not None:
            registry.ensure_current()

    async def call(self, _context, params, **_kwargs):
        if self.hold is not None:
            await self.hold.wait()
        return types.CallToolResult(
            content=[],
            structuredContent={
                "root": str(self.root),
                "arguments": params.arguments,
            },
        )


class _Session(_Gateway):
    def __init__(self, root, *, selection):
        super().__init__(root, selection=selection)
        self.tools = [
            tool.model_dump(mode="json", by_alias=True) for tool in self.tools
        ]

    async def call_tool(
        self,
        name,
        arguments,
        *,
        session_id,
        public_base_url,
        asserted_project_root,
    ):
        result = await self.call(
            None, types.CallToolRequestParams(name=name, arguments=arguments)
        )
        return {"value": result.structured_content, "text": None}


class SharedGatewayTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name).resolve()
        self.projects = self.base / "My_Repos"
        self.projects.mkdir()
        self.roots = [self._project(name) for name in ("alpha", "beta")]
        self.nested = self._project("nested/project")
        self.config_path = (
            self.base
            / "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.runtime.toml"
        )
        self._config(max_loaded=2)
        _Gateway.tools_by_root = {
            str(root): [_tool()] for root in (*self.roots, self.nested)
        }
        _Gateway.blacklist_by_root, _Gateway.hold = {}, None

    def _project(self, name):
        root = self.projects / name
        control = root / (".anechoic_" + root.name)
        RuntimeSelectionTests.manifest(
            self,
            control,
            name=root.name,
            prefix=root.name.upper(),
            component="C00",
        )
        return root

    def _config(self, max_loaded):
        self.config_path.write_text(
            "schema_version=1\n[shared_mcp]\n"
            f'projects_root="{self.projects}"\nhttp_port=8092\nmax_loaded_projects={max_loaded}\n'
        )

    async def _gateway(self):
        return await self.enterAsyncContext(
            backend_gateway(
                load_host_runtime_config(self.config_path), _Session
            )
        )

    async def test_single_project_catalog_and_routing_include_lifecycle(self):
        root = self.roots[0]
        self.config_path.write_text(
            (
                'schema_version=1\n[shared_mcp]\nproject_root="'
                f"{root}"
                '"\nhttp_port=8092\n'
            )
        )
        name = "atom_lifecycle_archive"
        _Gateway.tools_by_root[str(root)] = [_tool(), _tool(name)]
        gateway = await self._gateway()
        self.assertEqual({"echo", name}, {tool.name for tool in gateway.tools})
        for tool in ("echo", name):
            for selected, expected_error in (
                (root, False),
                (self.roots[1], True),
            ):
                result = await gateway.call(
                    None,
                    types.CallToolRequestParams(
                        name=tool,
                        arguments={
                            "project_root": str(selected),
                            "request": "x",
                        },
                    ),
                )
                self.assertEqual(expected_error, bool(result.is_error))
                if expected_error:
                    self.assertEqual(
                        ["outside_project_root"],
                        result.structured_content["diagnostics"],
                    )

    async def test_project_error_codes_do_not_depend_on_message_wording(self):
        from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND import (
            shared_backend_process as backend,
        )

        coordinator = backend.SharedBackend(
            load_host_runtime_config(self.config_path), _Session
        )
        for error, expected in (
            (
                backend.OutsideProjectRootError("a different explanation"),
                "outside_project_root",
            ),
            (
                backend.HostRuntimeConfigError("outside is mentioned here"),
                "invalid_project_root",
            ),
        ):
            with (
                self.subTest(error=error),
                patch.object(
                    backend, "resolve_host_project", side_effect=error
                ),
            ):
                with self.assertRaises(backend.SharedProjectRefusal) as caught:
                    coordinator.select(str(self.roots[0]))
                self.assertEqual(expected, str(caught.exception))

    async def test_omitted_call_arguments_report_missing_project_root(self):
        gateway = await self._gateway()
        result = await gateway.call(
            None, types.CallToolRequestParams(name="echo")
        )
        self.assertTrue(result.is_error)
        self.assertEqual(
            ["missing_project_root"], result.structured_content["diagnostics"]
        )

    async def test_current_backend_refuses_foreign_project_before_tool_call(
        self,
    ):
        gateway = await self._gateway()
        root = str(self.roots[0])
        foreign = await gateway.select_project(str(self.roots[1]))
        with patch.object(_Session, "call_tool") as call:
            status, envelope = await gateway.tool_rest(
                "POST",
                headers={
                    "X-Anechoic-Project-Instance": foreign["instance_id"]
                },
                json={
                    "name": "echo",
                    "arguments": {"project_root": root, "request": "x"},
                    "session_id": None,
                    "public_base_url": None,
                },
            )
        self.assertEqual(200, status)
        self.assertIsNone(envelope["project"])
        self.assertEqual(
            "project_declarations_stale", envelope["error"]["code"]
        )
        call.assert_not_called()

    async def test_lifecycle_reuses_selected_project_and_rejects_replaced_root(
        self,
    ):
        name = "atom_lifecycle_archive"
        _Gateway.tools_by_root = {
            str(root): [_tool(name)] for root in (*self.roots, self.nested)
        }
        gateway = await self._gateway()

        async def call(root):
            return await gateway.call(
                None,
                types.CallToolRequestParams(
                    name=name,
                    arguments={"project_root": str(root), "request": "x"},
                ),
            )

        first = await call(self.roots[0])
        second = await call(self.roots[0])
        other = await call(self.roots[1])
        self.assertFalse(first.is_error)
        self.assertFalse(second.is_error)
        self.assertFalse(other.is_error)
        self.assertEqual(str(self.roots[1]), other.structured_content["root"])
        outside = await call(self.base)
        self.assertTrue(outside.is_error)
        self.assertEqual(
            ["outside_project_root"], outside.structured_content["diagnostics"]
        )
        original = self.roots[0].with_name("alpha-original")
        self.roots[0].rename(original)
        self.roots[0].mkdir()
        replaced = await call(self.roots[0])
        self.assertTrue(replaced.is_error)

    async def test_concurrent_projects_keep_identical_native_payloads_isolated(
        self,
    ):
        gateway = await self._gateway()
        first, second = await asyncio.gather(
            *[
                gateway.call(
                    None,
                    types.CallToolRequestParams(
                        name="echo",
                        arguments={
                            "project_root": str(root),
                            "request": "same-id",
                        },
                    ),
                )
                for root in self.roots
            ]
        )
        self.assertEqual(
            [str(root) for root in self.roots],
            [
                first.structured_content["root"],
                second.structured_content["root"],
            ],
        )
        self.assertEqual(
            {"request": "same-id"}, first.structured_content["arguments"]
        )
        self.assertEqual(
            {"request": "same-id"}, second.structured_content["arguments"]
        )

    async def test_disabled_outside_and_schema_conflict_refuse(self):
        _Gateway.blacklist_by_root = {str(self.roots[0]): frozenset({"echo"})}
        gateway = await self._gateway()
        disabled = await gateway.call(
            None,
            types.CallToolRequestParams(
                name="echo",
                arguments={"project_root": str(self.roots[0]), "request": "x"},
            ),
        )
        outside = await gateway.call(
            None,
            types.CallToolRequestParams(
                name="echo",
                arguments={"project_root": str(self.base), "request": "x"},
            ),
        )
        self.assertTrue(disabled.is_error)
        self.assertTrue(outside.is_error)
        self.assertEqual(
            ["outside_project_root"], outside.structured_content["diagnostics"]
        )

        _Gateway.blacklist_by_root = {}
        _Gateway.tools_by_root[str(self.roots[1])] = [_tool(field="other")]
        conflict = await self._gateway()
        self.assertNotIn("echo", {tool.name for tool in conflict.tools})
        self.assertIn(
            "PROJECT_TOOL_CONTRACT_CONFLICT",
            [row["code"] for row in (await conflict.status())["warnings"]],
        )

    async def test_invalid_descriptor_is_quarantined_without_blocking_valid_tool(
        self,
    ):
        invalid = types.Tool(
            name="invalid",
            inputSchema={
                "$ref": "#/$defs/Args",
                "$defs": {"Args": {"type": "object"}},
            },
        )
        _Gateway.tools_by_root = {
            str(root): [_tool(), invalid]
            for root in (*self.roots, self.nested)
        }
        gateway = await self._gateway()

        self.assertIn(
            "PROJECT_TOOL_CONTRACT_INVALID",
            [row["code"] for row in (await gateway.status())["warnings"]],
        )
        async with InMemoryTransport(
            gateway.build_server(), raise_exceptions=True
        ) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                self.assertEqual(
                    {"echo"},
                    {tool.name for tool in (await client.list_tools()).tools},
                )
                accepted = await client.call_tool(
                    "echo",
                    {"project_root": str(self.roots[0]), "request": "ok"},
                )
                self.assertFalse(accepted.is_error)
                self.assertEqual(
                    {"request": "ok"}, accepted.structured_content["arguments"]
                )
                rejected = await client.call_tool(
                    "invalid", {"project_root": str(self.roots[0])}
                )
                self.assertTrue(rejected.is_error)

    async def test_stale_registration_is_rejected_before_shared_transport_dispatch(
        self,
    ):
        gateway = await self._gateway()

        class StaleRegistry:
            def ensure_current(self):
                raise ToolProtocolError(
                    "tool_registry_stale", "tool-registry-stale"
                )

        with (
            patch.object(_Session, "registry", StaleRegistry(), create=True),
            patch.object(
                _Session,
                "call_tool",
                side_effect=AssertionError("must not invoke provider"),
            ) as invoke,
        ):
            async with InMemoryTransport(
                gateway.build_server(), raise_exceptions=True
            ) as streams:
                async with ClientSession(*streams) as client:
                    await client.initialize()
                    refused = await client.call_tool(
                        "echo",
                        {
                            "project_root": str(self.roots[0]),
                            "request": "test",
                        },
                    )
                    self.assertTrue(refused.is_error)
                    self.assertEqual(
                        ["tool_registry_stale"],
                        refused.structured_content["diagnostics"],
                    )
                    invoke.assert_not_awaited()

    async def test_nested_project_uses_known_tool_but_new_name_and_secret_refuse(
        self,
    ):
        _Gateway.tools_by_root[str(self.nested)] = [
            _tool(),
            _tool(name="new_tool"),
        ]
        gateway = await self._gateway()
        known = await gateway.call(
            None,
            types.CallToolRequestParams(
                name="echo",
                arguments={"project_root": str(self.nested), "request": "x"},
            ),
        )
        new = await gateway.call(
            None,
            types.CallToolRequestParams(
                name="new_tool",
                arguments={"project_root": str(self.nested), "request": "x"},
            ),
        )
        secret = self.base / "SECRET_PROJECT_ROOT"
        secret.mkdir()
        rejected = await gateway.call(
            None,
            types.CallToolRequestParams(
                name="echo",
                arguments={"project_root": str(secret), "request": "x"},
            ),
        )
        self.assertEqual(str(self.nested), known.structured_content["root"])
        self.assertEqual(
            ["tool_unavailable"], new.structured_content["diagnostics"]
        )
        self.assertNotIn(
            "SECRET_PROJECT_ROOT",
            json.dumps(rejected.model_dump(by_alias=True)),
        )


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
