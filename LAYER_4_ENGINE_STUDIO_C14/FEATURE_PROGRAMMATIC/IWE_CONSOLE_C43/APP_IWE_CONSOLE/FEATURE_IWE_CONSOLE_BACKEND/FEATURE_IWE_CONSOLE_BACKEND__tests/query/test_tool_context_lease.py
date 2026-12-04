import asyncio
import json
from unittest.mock import AsyncMock, Mock

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.sessions.server.shared_backend_process import (
    SharedBackend,
    SharedProjectRefusal,
)


def test_context_lease_is_released_when_reader_closes():
    async def check():
        backend = SharedBackend(
            Mock(max_loaded_projects=1),
            gateway_factory=lambda *_: None,
        )
        entry = Mock(
            gateway=Mock(
                tool_context=AsyncMock(
                    return_value={"database_socket": "/tmp/db"}
                )
            )
        )
        selection = Mock(instance_id="a" * 64)
        backend.frontier = object()
        backend._lease = AsyncMock(return_value=(entry, selection))
        backend._current_config = lambda: None
        backend._current_tool = AsyncMock(return_value=(selection, None))
        backend._remember = lambda _: {
            "prefix": "AN",
            "instance_id": selection.instance_id,
        }
        backend.pool.release = AsyncMock()
        request = Mock(
            json=AsyncMock(
                return_value={
                    "name": "atom_lifecycle_change_atom_status",
                    "arguments": {"project_root": "/project"},
                    "session_id": None,
                    "public_base_url": None,
                }
            ),
            headers={"X-Anechoic-Project-Instance": selection.instance_id},
        )
        response = await backend.lease_tool_context(request)
        first = json.loads(await anext(response.body_iterator))
        assert first["result"]["database_socket"] == "/tmp/db"
        backend.pool.release.assert_not_awaited()
        await response.body_iterator.aclose()
        await asyncio.sleep(0)
        backend.pool.release.assert_awaited_once_with(entry)

        backend.pool.release.reset_mock()
        request.headers["X-Anechoic-Project-Instance"] = "b" * 64
        stale = await backend.lease_tool_context(request)
        assert (
            json.loads(stale.body)["error"]["code"]
            == "project_declarations_stale"
        )
        backend.pool.release.assert_awaited_once_with(entry)

        backend.pool.release.reset_mock()
        request.headers["X-Anechoic-Project-Instance"] = selection.instance_id
        backend._current_tool = AsyncMock(
            side_effect=SharedProjectRefusal("tool_unavailable")
        )
        refused = await backend.lease_tool_context(request)
        assert json.loads(refused.body)["error"]["code"] == "tool_unavailable"
        backend.pool.release.assert_awaited_once_with(entry)

    asyncio.run(check())


def test_tool_context_uses_the_pinned_project_binding(tmp_path):
    import os
    from unittest.mock import patch
    import httpx2
    from starlette.applications import Starlette
    from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.process.backend_process import (
        _tool_context_route,
    )

    async def check():
        selected = Mock(
            root=tmp_path,
            control_root=tmp_path / ".anechoic",
            manifest_path=tmp_path / ".anechoic" / "AN-S-1.md",
            project_prefix="AN",
            manifest_sha256="digest",
        )
        owner = Mock(
            selection=Mock(project_root=str(tmp_path)),
            available=True,
            database_socket=tmp_path / "db.sock",
        )
        app = Starlette(routes=[_tool_context_route(owner, "instance")])
        target = "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.project_admission.pinned_project"
        async with httpx2.AsyncClient(
            transport=httpx2.ASGITransport(app=app), base_url="http://peer"
        ) as client:
            with (
                patch(target, return_value=selected),
                patch.dict(
                    os.environ, {"ANECHOIC_TOOL_CONTEXT_TOKEN": "secret"}
                ),
            ):
                headers = {"X-Anechoic-Tool-Context-Token": "secret"}
                good = await client.get(
                    "/tool-context",
                    params={"instance_id": "instance"},
                    headers=headers,
                )
                assert good.json()["result"]["binding"]["root"] == str(
                    tmp_path
                )
                assert good.json()["result"]["binding"][
                    "manifest_path"
                ] == str(selected.manifest_path)
                denied = await client.get(
                    "/tool-context",
                    params={"instance_id": "other"},
                    headers=headers,
                )
                assert "error" in denied.json()
                untrusted = await client.get(
                    "/tool-context", params={"instance_id": "instance"}
                )
                assert untrusted.json()["error"]["code"] == "tool_unavailable"
                duplicate = await client.get(
                    "/tool-context",
                    params={"instance_id": "instance"},
                    headers=[
                        ("X-Anechoic-Tool-Context-Token", "secret"),
                        ("X-Anechoic-Tool-Context-Token", "secret"),
                    ],
                )
                assert duplicate.json()["error"]["code"] == "tool_unavailable"

    asyncio.run(check())


def test_query_stream_releases_lease_when_response_cannot_start():
    async def check():
        backend = SharedBackend(Mock(max_loaded_projects=1))
        entry = Mock(gateway=Mock(selected_launch_id="launch"))
        selection = Mock(instance_id="a" * 64)
        backend.frontier = object()
        backend._lease = AsyncMock(return_value=(entry, selection))
        backend._current_config = lambda: None
        backend._current_tool = AsyncMock(return_value=(selection, "launch"))
        backend._remember = lambda _: {
            "prefix": "AN",
            "instance_id": selection.instance_id,
        }
        backend.pool.release = AsyncMock()
        response = await backend.dispatch(
            {
                "name": "query_run",
                "arguments": {"project_root": "/project"},
                "session_id": None,
                "public_base_url": None,
            },
            expected_instance=selection.instance_id,
            stream=True,
        )
        backend.pool.release.assert_not_awaited()

        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}

        async def send(_message):
            raise OSError("connection closed")

        from starlette.requests import ClientDisconnect

        try:
            await response(
                {"type": "http", "asgi": {"spec_version": "2.4"}},
                receive,
                send,
            )
        except ClientDisconnect:
            pass
        backend.pool.release.assert_awaited_once_with(entry)

    asyncio.run(check())
