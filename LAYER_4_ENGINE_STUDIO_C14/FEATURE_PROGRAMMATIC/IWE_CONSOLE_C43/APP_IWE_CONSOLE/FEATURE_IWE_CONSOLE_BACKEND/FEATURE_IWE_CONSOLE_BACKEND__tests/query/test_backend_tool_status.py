"""Exercise the actual Tool callback across the HTTP boundary."""

from unittest.mock import AsyncMock, Mock, NonCallableMock

import os
from pathlib import Path
import subprocess
import tempfile
import sys
import unittest
from unittest.mock import patch

import httpx2
from starlette.applications import Starlette
from starlette.routing import Route

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.backend_tool_api import (
    BackendToolAPI,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.project_tool_session import (
    ProjectToolSession,
    ToolProtocolError as SessionError,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.tool_registry_runtime import (
    ToolInputValidationError,
    ToolRegistryStaleError,
)


class Registry:
    def __init__(self):
        self.ensure_current = Mock(return_value=None)

    def permits(self, name):
        return name != "missing"

    async def call(self, name, arguments, *, context):
        if name == "invalid":
            raise ToolInputValidationError("bad arguments")
        if name == "stale":
            raise ToolRegistryStaleError("changed")
        if name == "broken":
            raise RuntimeError("secret detail")
        if name == "refused":
            raise ValueError("SQL refused")
        if name == "nan":
            return {"value": float("nan")}
        return {"ok": True}


def make_tool_app():
    """Build the production callback with a deterministic local registry."""
    selection = NonCallableMock(
        spec_set=["instance_id", "root", "host_root"],
        instance_id="test",
        root=Path("/test"),
        host_root=None,
    )
    api = BackendToolAPI(
        NonCallableMock(spec_set=["selection"], selection=selection), {}
    )
    api._registry, api._selection, api._blacklist = (
        Registry(),
        selection,
        frozenset(),
    )
    return Starlette(routes=[Route("/", api.invoke, methods=["POST"])])


def envelope(name):
    return {
        "name": name,
        "arguments": {},
        "instance_id": "test",
        "session_id": None,
        "public_base_url": None,
        "asserted_project_root": None,
    }


class ToolStatusTests(unittest.IsolatedAsyncioTestCase):
    async def test_direct_lifecycle_binding_includes_selected_manifest(self):

        selection = Mock(
            root=Path("/project"),
            host_root=None,
            control_root=Path("/project/.anechoic"),
            control_relative=Path(".anechoic"),
            manifest_path=Path("/project/.anechoic/manifest.md"),
            project_prefix="AN",
            manifest_sha256="a" * 64,
            instance_id="test",
        )
        api = BackendToolAPI(
            Mock(selection=selection, typed_publication=False), {}
        )
        api._selection = selection
        api._database_socket = "/tmp/database.sock"
        invoke = AsyncMock(return_value={"result": {}})
        with patch.object(
            sys.modules[BackendToolAPI.__module__], "invoke_lifecycle", invoke
        ):
            await api._direct_lifecycle(
                "atom_lifecycle_change_atom_status",
                envelope("atom_lifecycle_change_atom_status"),
            )
        self.assertEqual(
            str(selection.manifest_path),
            invoke.await_args.args[3]["manifest_path"],
        )

    def test_console_interface_does_not_import_kernel_modules(self):
        engine = Path(__file__).resolve().parents[6]
        script = """
import sys
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND import FEATURE_IWE_CONSOLE_BACKEND__shared

kernel = "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59"
loaded = {name for name in sys.modules if name == kernel or name.startswith(kernel + ".")}
assert not loaded, loaded
"""
        subprocess.run(
            [sys.executable, "-B", "-c", script],
            cwd=engine,
            env={**os.environ, "PYTHONPATH": str(engine)},
            check=True,
        )

    def test_status_aliases_dispatch_and_descriptors(self):
        from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_operations import (
            WorkbenchOperations,
        )
        from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_tools import (
            native_tools,
        )

        status = Mock(return_value={"mode": "live_index"})
        operations = WorkbenchOperations(
            query_owner=NonCallableMock(
                spec_set=["status"],
                status=status,
            )
        )
        tools = {tool.name: tool for tool in native_tools()}
        for name in ("iwe_console_status", "workbench_status"):
            schema = tools[name].input_schema
            self.assertEqual(
                {"type": "boolean"}, schema["properties"]["include_health"]
            )
            self.assertEqual({"mode": "live_index"}, operations.call(name, {}))
            status.assert_called_with()
            operations.call(name, {"include_health": True})
            status.assert_called_with(include_health=True)
            with self.assertRaises(ValueError):
                operations.call(name, {"extra": True})
            with self.assertRaises(ValueError):
                operations.call(name, {"include_health": 1})

    def test_status_blacklist_blocks_both_names(self):
        module = (
            "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.backe"
            "nd_tool_api"
        )
        selection = NonCallableMock(
            spec_set=["root", "parameters"], root=Path("/test"), parameters={}
        )
        api = BackendToolAPI(
            NonCallableMock(spec_set=["selection"], selection=selection), {}
        )
        with (
            patch(f"{module}.pinned_project", return_value=selection),
            patch(
                f"{module}.load_active_registry",
                return_value=NonCallableMock(
                    spec_set=["global_blacklist"], global_blacklist=frozenset()
                ),
            ),
            patch(f"{module}.project_tool_policy") as policy,
        ):
            for name in ("workbench_status", "iwe_console_status"):
                policy.return_value = ([name], True)
                self.assertEqual(
                    {"workbench_status", "iwe_console_status"}, api._load()[2]
                )

    def test_read_only_catalog_matches_serving_policy_without_owner(self):
        module = sys.modules[BackendToolAPI.__module__]
        selection = Mock(
            root=Path("/project"),
            control_root=Path("/project/.anechoic"),
            control_relative=Path(".anechoic"),
            host_root=None,
            instance_id="instance",
            manifest_sha256="a" * 64,
            parameters={},
        )
        names = (
            "query_run",
            "query_template",
            "workbench_status",
            "iwe_console_status",
            "local_release_command",
            "allowed",
        )
        tools = [Mock(name=name) for name in names]
        for tool, name in zip(tools, names, strict=True):
            tool.name = name
            tool.model_dump.return_value = {"name": name}
        registry = Mock(tools=tools, global_blacklist=frozenset())
        api = BackendToolAPI(Mock(selection=selection), {})
        with (
            patch.object(
                module, "pinned_project", return_value=selection
            ) as pin,
            patch.object(
                module, "load_active_registry", return_value=registry
            ),
            patch.object(
                module,
                "project_tool_policy",
                return_value=(["query_run", "workbench_status"], False),
            ),
            patch(
                "subprocess.Popen",
                side_effect=AssertionError("unexpected process"),
            ),
        ):
            rows = module.read_only_tool_catalog(selection)
            serving_blacklist = api._load()[2]
        self.assertEqual(
            pin.call_args_list[0].args[0].control_root, ".anechoic"
        )
        self.assertEqual([{"name": "allowed"}], rows)
        self.assertEqual(
            set(names) - {"allowed"}, serving_blacklist.intersection(names)
        )
        registry.ensure_current.assert_called_once()

    def test_packaged_catalog_matches_serving_without_project_start(self):
        module = sys.modules[BackendToolAPI.__module__]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            selection = Mock(
                root=root,
                control_root=root / "_anechoic_test",
                control_relative=Path("_anechoic_test"),
                host_root=None,
                instance_id="instance",
                manifest_sha256="a" * 64,
                parameters={},
            )
            owner = Mock(selection=selection)
            api = BackendToolAPI(owner, {})
            with (
                patch.object(module, "pinned_project", return_value=selection),
                patch(
                    "subprocess.Popen",
                    side_effect=AssertionError("unexpected process"),
                ),
            ):
                rows = module.read_only_tool_catalog(selection)
                registry, _, blocked = api._load()
                expected = [
                    tool.model_dump(by_alias=True, mode="json")
                    for tool in registry.tools
                    if tool.name not in blocked
                ]
            self.assertTrue(rows)
            self.assertEqual(expected, rows)
            self.assertEqual([], list(root.iterdir()))

    def test_read_only_catalog_rejects_changed_manifest(self):
        module = sys.modules[BackendToolAPI.__module__]
        selected = Mock(
            root=Path("/project"),
            control_root=Path("/project/.anechoic"),
            control_relative=Path(".anechoic"),
            host_root=None,
            instance_id="instance",
            manifest_sha256="a" * 64,
        )
        with (
            patch.object(
                module, "pinned_project", side_effect=ValueError("changed")
            ),
            patch.object(module, "load_active_registry") as load,
            self.assertRaises(ToolRegistryStaleError),
        ):
            module.read_only_tool_catalog(selected)
        load.assert_not_called()

    def _assert_tool_response(self, response, status, code):
        self.assertEqual(response.status_code, status)
        if code is None:
            self.assertEqual(
                response.json()["result"]["value"],
                {"ok": True},
            )
            return
        fault = response.json()["error"]
        self.assertEqual(fault["code"], code)
        if code == "internal":
            self.assertNotIn("secret detail", str(fault))
        with self.assertRaises(SessionError) as caught:
            ProjectToolSession._response(response)
        self.assertEqual(caught.exception.code, code)
        self.assertEqual(caught.exception.tool_result, fault["tool_result"])

    async def test_status_and_client_decoding(self):
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=make_tool_app()),
            base_url="http://test",
        ) as client:
            with patch(
                (
                    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.b"
                    "ackend_tool_api.report_failure"
                ),
                return_value=(None, None),
            ):
                for name, status, code in (
                    ("ok", 200, None),
                    ("invalid", 400, "tool_input_invalid"),
                    ("broken", 500, "internal"),
                    ("nan", 500, "internal"),
                    ("refused", 400, "value_error"),
                    ("stale", 200, "tool_registry_stale"),
                    ("missing", 200, "tool_unavailable"),
                ):
                    with self.subTest(name=name):
                        response = await client.post("/", json=envelope(name))
                        self._assert_tool_response(response, status, code)
                response = await client.post("/", json={})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(
                    response.json()["error"]["code"], "value_error"
                )
                response = await client.post("/", content="{")
                self.assertEqual(response.status_code, 400)
                self.assertEqual(
                    response.json()["error"]["code"], "value_error"
                )
