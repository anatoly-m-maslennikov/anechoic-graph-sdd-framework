import asyncio
import socket

import httpx2
import pytest
from mcp.server.lowlevel import Server

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.http_server import (
    _private_sockets,
    create_app,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.shared_backend import (
    SharedBackendGateway,
)


class Gateway:
    ready = True

    async def initialize(self):
        pass

    async def close(self):
        pass

    def build_server(self):
        return Server("private-test")


def test_private_mcp_does_not_publish_browser_or_tool_routes(tmp_path):
    async def check():
        app = create_app(tmp_path, runtime_gateway=Gateway(), mcp_only=True)
        async with (
            app.starlette_app.router.lifespan_context(app.starlette_app),
            httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=app),
                base_url="http://localhost:8092",
            ) as client,
        ):
            assert (await client.get("/")).status_code == 404
            assert (
                await client.get("/anechoic/iwe-console/test")
            ).status_code == 404
            assert (await client.post("/anechoic/mcp")).status_code != 404

    asyncio.run(check())


def test_private_sockets_require_owned_private_directory(tmp_path):
    tmp_path.chmod(0o700)
    peer = tmp_path / "api.sock"
    server = tmp_path / "mcp.sock"
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.bind(str(peer))
        _private_sockets(str(server), str(peer))
        tmp_path.chmod(0o755)
        with pytest.raises(ValueError):
            _private_sockets(str(server), str(peer))


def test_shared_gateway_attaches_without_owning_the_backend(tmp_path):
    async def check():
        peer = tmp_path / "api.sock"
        gateway = SharedBackendGateway(None, backend_socket=str(peer))
        assert await gateway._start_backend() == peer
        assert gateway._process is None
        await gateway.close()

    asyncio.run(check())


def test_shared_stream_checks_project_and_terminal():
    import json

    async def check():
        instance = "a" * 64
        frames = [
            {
                "type": "project",
                "project": {"prefix": "AN", "instance_id": instance},
            },
            {"type": "columns", "columns": [{"name": "v", "type": "INTEGER"}]},
            {"type": "row", "values": [1]},
            {"type": "done", "row_count": 1},
        ]

        async def peer(request):
            assert request.headers["accept"] == "application/x-ndjson"
            return httpx2.Response(
                200,
                headers={"content-type": "application/x-ndjson"},
                content="".join(
                    json.dumps(frame) + "\n" for frame in frames
                ).encode(),
            )

        gateway = SharedBackendGateway(None)
        async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(peer), base_url="http://workbench"
        ) as client:
            gateway._http = client

            async def collect():
                return [
                    frame
                    async for frame in gateway.astream_tool(
                        "query_run", {}, project_instance_id=instance
                    )
                ]

            assert [frame["type"] for frame in await collect()] == [
                "columns",
                "row",
                "done",
            ]
            frames[0]["project"]["instance_id"] = "b" * 64
            with pytest.raises(RuntimeError) as wrong_project:
                await collect()
            assert type(wrong_project.value).__name__ == "ToolProtocolError"
            assert wrong_project.value.code == "project_receipt_mismatch"
            frames[0]["project"]["instance_id"] = instance
            frames.pop()
            received = []
            with pytest.raises(RuntimeError) as incomplete:
                async for frame in gateway.astream_tool(
                    "query_run", {}, project_instance_id=instance
                ):
                    received.append(frame["type"])
            assert type(incomplete.value).__name__ == "ToolProtocolError"
            assert incomplete.value.code == "tool_runtime_failure"
            assert received == ["columns", "row"]

    asyncio.run(check())
