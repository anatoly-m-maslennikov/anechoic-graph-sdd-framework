"""The shared HTTP coordinator keeps its Project lease during a child write."""

import asyncio
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

import httpx2
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.sessions.config._package__shared import (  # fmt: skip
    host_runtime_config,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.sessions.server._package__shared import (  # fmt: skip
    shared_backend_process,
)


_NAME = "atom_lifecycle_update"


def _project(parent, name):
    root = parent / name
    control = root / f".anechoic_{name}"
    control.mkdir(parents=True)
    prefix = name.upper()
    (control / f"{prefix}-S-001-PROJECT_MANIFEST--declare.md").write_text(
        "---\n"
        f"identity: {{atom_id: {prefix}-S-001}}\n"
        "context: {container: {component: C00}, tier: -1, template: project_"
        "manifest}\n"
        "state: {status: active, version: 1}\n"
        "---\n\n## Claim\n\n### Formal Claim\n\n```python\n"
        "from anechoic.formal_claims import declare_entity\n"
        "from anechoic.model import ProjectManifest\n"
        "declare_entity(entity_name='Project Manifest', "
        f"instance=ProjectManifest(name={name!r}, prefix={prefix!r}))\n"
        "```\n",
        encoding="utf-8",
    )
    return root


class ChildHTTP:
    "Return the native health, catalog and Tool envelopes over the HTTP boundary."

    def __init__(self):
        self.started = asyncio.Event()
        self.finish = asyncio.Event()
        self.posted = []
        self.bindings = {}
        self.popen = subprocess.Popen

    def start(self, command, **options):
        if "--socket" not in command or "--instance-id" not in command:
            return self.popen(command, **options)
        socket = command[command.index("--socket") + 1]
        self.bindings[socket] = {
            key: command[command.index(flag) + 1]
            for key, flag in (
                ("instance_id", "--instance-id"),
                ("manifest_sha256", "--manifest-sha256"),
            )
        }
        return Mock(
            spec_set=["pid", "poll", "stdin", "wait"],
            pid=123,
            stdin=None,
            poll=Mock(return_value=None),
            wait=Mock(return_value=0),
        )

    def transport(self, *, uds):
        async def request_message(request):
            match request.method, request.url.path:
                case "GET", "/health":
                    value = {
                        "ready": True,
                        "pid": 123,
                        "kernel_pid": 124,
                        **self.bindings[uds],
                    }
                case "GET", "/":
                    value = {
                        "result": {
                            "tools": [
                                {
                                    "name": _NAME,
                                    "inputSchema": {"type": "object"},
                                }
                            ],
                            "blacklist": [],
                        }
                    }
                case "POST", "/":
                    self.posted.append(json.loads(request.content))
                    self.started.set()
                    await self.finish.wait()
                    value = {"result": {"value": {}, "text": None}}
                case _:
                    raise AssertionError(
                        (
                            "Unexpected child request "
                            f"{request.method}"
                            " "
                            f"{request.url.path}"
                        )
                    )
            return httpx2.Response(200, json=value)

        return httpx2.MockTransport(request_message)


class ProjectToolSessionTests(unittest.IsolatedAsyncioTestCase):
    async def test_cancellation_holds_lease_until_dispatched_tool_finishes_without_replay(
        self,
    ):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        projects = root / "projects"
        alpha, beta = (_project(projects, name) for name in ("alpha", "beta"))
        settings = root / "host.toml"
        settings.write_text(
            f'schema_version=1\n[shared_mcp]\nprojects_root="{projects}"\n'
            "http_port=8092\nmax_loaded_projects=1\n",
            encoding="utf-8",
        )
        app = shared_backend_process.create_app(
            host_runtime_config.load_host_runtime_config(settings)
        )
        child = ChildHTTP()
        with (
            patch.object(subprocess, "Popen", child.start),
            patch.object(httpx2, "AsyncHTTPTransport", child.transport),
        ):
            async with app.router.lifespan_context(app):
                async with httpx2.AsyncClient(
                    transport=httpx2.ASGITransport(app=app),
                    base_url="http://shared",
                ) as client:
                    await self._assert_cancelled_write(
                        client, child, alpha, beta
                    )

    def _invoke(self, client, root):
        return client.post(
            "/",
            json={
                "name": _NAME,
                "arguments": {"project_root": str(root)},
                "session_id": "operator",
                "public_base_url": None,
            },
        )

    async def _assert_cancelled_write(self, client, child, alpha, beta):
        selected = await client.post(
            "/selection", json={"project_root": str(alpha)}
        )
        instance_id = selected.json()["result"]["instance_id"]
        call = asyncio.create_task(self._invoke(client, alpha))
        try:
            await asyncio.wait_for(child.started.wait(), 5)
            call.cancel()
            await asyncio.sleep(0)
            self.assertFalse(call.done())
            busy = await asyncio.wait_for(self._invoke(client, beta), 5)
            self.assertEqual(
                "project_gateway_busy", busy.json()["error"]["code"]
            )
        finally:
            child.finish.set()
            (outcome,) = await asyncio.wait_for(
                asyncio.gather(call, return_exceptions=True), 5
            )
        self.assertIsInstance(outcome, asyncio.CancelledError)
        self.assertEqual(
            [
                {
                    "name": _NAME,
                    "arguments": {},
                    "instance_id": instance_id,
                    "session_id": "operator",
                    "public_base_url": None,
                    "asserted_project_root": str(alpha),
                }
            ],
            child.posted,
        )
        ready = await self._invoke(client, beta)
        self.assertEqual({"value": {}, "text": None}, ready.json()["result"])


class SelectedHostBindingTests(unittest.IsolatedAsyncioTestCase):
    async def test_shared_recheck_preserves_host_defaults_and_refuses_drift(
        self,
    ):
        from dataclasses import replace
        from unittest.mock import AsyncMock
        from ._selected_publication_fixtures import _fixture_selection

        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            root = _project(root, "example")
            manifest = Mock()
            manifest.name, manifest.prefix, manifest.parameters = (
                "example",
                "EXAMPLE",
                {},
            )
            raw = _fixture_selection(
                root, ".anechoic_example", validator=lambda *_: manifest
            )
            config = host_runtime_config.HostRuntimeConfig(
                root / "host.toml", root, 8092, "c" * 64, single_project=True
            )
            original = host_runtime_config.resolve_host_project(
                config, root, selector=lambda _: raw
            )
            gateway = object.__new__(shared_backend_process.ProjectToolSession)
            gateway.selection = original
            gateway._selected_launch_id = (
                "12345678-1234-4234-8234-123456789abc"
            )
            gateway._catalog_digest = "same"
            gateway._process = object()
            gateway._http = object()
            gateway._checked_selected_backend = Mock()
            gateway.selected_candidate = AsyncMock(
                return_value=(
                    gateway._selected_launch_id,
                    {"tools": [], "blacklist": []},
                    "same",
                )
            )

            async def adopt(_entry, _selected, install):
                install()

            backend = shared_backend_process.SharedBackend(config)
            backend.pool = Mock(adopt_selected=AsyncMock(side_effect=adopt))
            entry = Mock(
                selection=original,
                gateway=gateway,
                adoption_lock=asyncio.Lock(),
            )
            target = "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.sessions.server.shared_backend_process.select_runtime_project"
            with patch(target, return_value=raw) as select:
                selected, launch = await backend._selected_tool(entry)
            self.assertEqual(original, selected)
            self.assertEqual(gateway._selected_launch_id, launch)
            select.assert_called_once_with(
                root,
                control_root=".anechoic_example",
                instance_id=raw.instance_id,
                host_root=None,
            )
            self.assertEqual(
                "disk",
                selected.parameters["runtime"]["iwe_console"]["storage"],
            )
            self.assertEqual(
                "files", selected.parameters["runtime"]["journal"]["storage"]
            )
            for changed, digest in (
                (replace(raw, manifest_sha256="d" * 64), "same"),
                (
                    replace(
                        raw,
                        parameters={
                            "project_mcp": {"release_workflows_enabled": True}
                        },
                    ),
                    "same",
                ),
                (raw, "changed"),
            ):
                gateway.selected_candidate.return_value = (
                    launch,
                    {"tools": [], "blacklist": []},
                    digest,
                )
                with patch(target, return_value=changed):
                    with self.assertRaisesRegex(
                        shared_backend_process.ToolProtocolError,
                        "Selected launch binding changed",
                    ):
                        await backend._selected_tool(entry)

            gateway.selected_candidate.reset_mock()
            with patch(
                target, return_value=replace(raw, instance_id="e" * 64)
            ):
                with self.assertRaisesRegex(
                    shared_backend_process.SharedProjectRefusal,
                    "project_declarations_stale",
                ):
                    await backend._selected_tool(entry)
            gateway.selected_candidate.assert_not_awaited()
            explicit = replace(
                raw,
                parameters={"runtime": {"iwe_console": {"storage": "memory"}}},
            )
            preserved = host_runtime_config.resolve_host_project(
                config, root, selector=lambda _: explicit
            )
            self.assertEqual(
                "memory",
                preserved.parameters["runtime"]["iwe_console"]["storage"],
            )

            gateway.selection = raw
            gateway.selected_candidate.return_value = (
                launch,
                {"tools": [], "blacklist": []},
                "same",
            )
            entry.selection = raw
            pinned = object.__new__(shared_backend_process.PinnedBackend)
            pinned.pool = Mock(adopt_selected=AsyncMock(side_effect=adopt))
            with patch(target, return_value=raw) as select:
                pinned_selection, _ = await pinned._selected_tool(entry)
            self.assertEqual(raw, pinned_selection)
            select.assert_called_once_with(
                str(root),
                control_root=".anechoic_example",
                instance_id=raw.instance_id,
                host_root=None,
            )


class ProjectCloseSettlementTests(unittest.IsolatedAsyncioTestCase):
    async def test_second_close_waits_for_the_actual_child_wait(self):
        import threading

        session = shared_backend_process.ProjectToolSession(
            Path("/project"), selection=None
        )
        started = asyncio.Event()
        release = threading.Event()
        loop = asyncio.get_running_loop()

        def wait():
            loop.call_soon_threadsafe(started.set)
            release.wait()
            return 0

        session._process = Mock(stdin=None, wait=Mock(side_effect=wait))
        first = asyncio.create_task(session.close())
        try:
            await started.wait()
            second = asyncio.create_task(session.close())
            await asyncio.sleep(0)
            self.assertFalse(second.done())
        finally:
            release.set()
        await first
        await second
        session._process.wait.assert_called_once()

    async def test_failed_child_wait_stays_unconfirmed_on_second_close(self):
        session = shared_backend_process.ProjectToolSession(
            Path("/project"), selection=None
        )
        session._process = Mock(
            stdin=None, wait=Mock(side_effect=OSError("wait failed"))
        )
        with self.assertRaisesRegex(OSError, "wait failed"):
            await session.close()
        with self.assertRaisesRegex(RuntimeError, "settlement is unconfirmed"):
            await session.close()
        session._process.wait.assert_called_once()

    async def test_nonzero_parent_exit_does_not_prove_child_settlement(self):
        session = shared_backend_process.ProjectToolSession(
            Path("/project"), selection=None
        )
        session._process = Mock(stdin=None, wait=Mock(return_value=-9))
        with self.assertRaisesRegex(
            RuntimeError, "without confirmed shutdown"
        ):
            await session.close()
        with self.assertRaisesRegex(RuntimeError, "settlement is unconfirmed"):
            await session.close()

    async def test_selected_backend_reports_failed_lifespan_shutdown(self):
        from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.process._package__shared import (
            backend_process,
        )

        stopped = Mock()
        stopped.is_set.return_value = False
        server = Mock()
        server.lifespan.error_occurred = False
        server.lifespan.shutdown_failed = True
        with (
            patch.object(backend_process, "SelectedBackend"),
            patch.object(backend_process.uvicorn, "Config"),
            patch.object(backend_process, "_OwnerServer", return_value=server),
        ):
            with self.assertRaisesRegex(
                RuntimeError, "shutdown is unconfirmed"
            ):
                backend_process._serve_selected(
                    Mock(), Path("/tmp/test.sock"), stopped, {}, Mock()
                )
            server.lifespan.shutdown_failed = False
            backend_process._serve_selected(
                Mock(), Path("/tmp/test.sock"), stopped, {}, Mock()
            )
        self.assertEqual(server.run.call_count, 2)
