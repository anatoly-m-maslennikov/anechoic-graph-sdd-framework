import asyncio
import os
import socket
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx2
import uvicorn
from FEATURE_PROGRAMMATIC.STUDIO_INGRESS_C117.STUDIO_INGRESS_C117__shared import (
    _headers,
    create_app,
)
from starlette.applications import Starlette
from starlette.responses import JSONResponse, StreamingResponse
from starlette.routing import Route


@asynccontextmanager
async def server(app, sock):
    server = uvicorn.Server(
        uvicorn.Config(app, log_level="critical", lifespan="on")
    )
    task = asyncio.create_task(server.serve(sockets=[sock]))
    try:
        while not server.started:
            if task.done():
                await task
                raise RuntimeError("Fixture server exited before readiness")
            await asyncio.sleep(0.01)
        yield
    finally:
        server.should_exit = True
        await task
        sock.close()


def unix_socket(path):
    sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sock.bind(str(path))
    sock.listen()
    return sock


def test_routes_and_streams_without_buffering():
    with TemporaryDirectory(prefix="an4187-", dir="/tmp") as directory:
        asyncio.run(_routes_and_streams(Path(directory).resolve()))


async def _routes_and_streams(tmp_path):
    canceled = asyncio.Event()
    release = asyncio.Event()

    async def mcp(request):
        async def chunks():
            try:
                yield b"first\n"
                await release.wait()
                yield b"second\n"
            finally:
                canceled.set()

        return StreamingResponse(chunks(), media_type="text/event-stream")

    async def backend(request):
        return JSONResponse(
            {"path": request.url.path, "host": request.headers["host"]}
        )

    mcp_app = Starlette(routes=[Route("/anechoic/mcp", mcp)])
    api_app = Starlette(
        routes=[Route("/{path:path}", backend, methods=["GET", "POST"])]
    )
    mcp_path, api_path = tmp_path / "mcp.sock", tmp_path / "api.sock"
    mcp_sock, api_sock = unix_socket(mcp_path), unix_socket(api_path)
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    port = listener.getsockname()[1]
    async with (
        server(mcp_app, mcp_sock),
        server(api_app, api_sock),
        server(create_app(str(mcp_path), str(api_path)), listener),
        httpx2.AsyncClient(
            base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=None
        ) as client,
    ):
        result = await client.post("/", content=b"{}")
        assert result.json() == {"path": "/", "host": f"127.0.0.1:{port}"}
        assert (
            await client.get("/anechoic/iwe-console/demo")
        ).status_code == 200
        assert (await client.get("/other")).status_code == 404
        async with client.stream("GET", "/anechoic/mcp") as response:
            iterator = response.aiter_bytes()
            assert await anext(iterator) == b"first\n"
        await canceled.wait()


def test_connection_headers_are_not_forwarded():
    assert _headers(
        [
            (b"connection", b"x-private"),
            (b"x-private", b"x"),
            (b"host", b"localhost"),
        ]
    ) == [(b"host", b"localhost")]


def test_sdk_mcp_and_browser_paths_use_the_backend():
    with TemporaryDirectory(prefix="an4187-", dir="/tmp") as directory:
        asyncio.run(_sdk_mcp_and_browser_paths(Path(directory).resolve()))


async def _sdk_mcp_and_browser_paths(tmp_path):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    calls = []
    invocations = []
    instance = "a" * 64
    descriptor = {
        "name": "example",
        "description": "Example",
        "inputSchema": {
            "type": "object",
            "properties": {"project_root": {"type": "string"}},
            "required": ["project_root"],
        },
    }

    async def backend(request):
        calls.append((request.method, request.url.path))
        if request.url.path == "/health":
            return JSONResponse(
                {
                    "result": {
                        "pid": 123,
                        "initialized": True,
                        "advertised_tools": ["example"],
                    }
                }
            )
        if request.url.path == "/selection":
            return JSONResponse({"result": {"instance_id": instance}})
        if request.method == "GET":
            return JSONResponse({"result": {"tools": [descriptor]}})
        invocations.append(await request.json())
        return JSONResponse(
            {
                "result": {"value": {"ok": True}, "text": None},
                "project": {"prefix": "AN", "instance_id": instance},
            }
        )

    api = Starlette(
        routes=[Route("/{path:path}", backend, methods=["GET", "POST"])]
    )
    workbench_path = tmp_path / "workbench.sock"
    api_path, mcp_path = tmp_path / "api.sock", tmp_path / "mcp.sock"
    workbench_sock = unix_socket(workbench_path)
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    port = listener.getsockname()[1]

    @asynccontextmanager
    async def peer_process(module, own_socket, peer_flag, peer_socket):
        process = await asyncio.create_subprocess_exec(
            sys.executable,
            "-B",
            "-m",
            module,
            "--socket",
            str(own_socket),
            peer_flag,
            str(peer_socket),
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        try:
            while not own_socket.exists():
                if process.returncode is not None:
                    raise RuntimeError("Peer process exited during startup")
                await asyncio.sleep(0.02)
            yield process
        finally:
            if process.returncode is None:
                process.terminate()
            await process.wait()

    async with (
        server(api, workbench_sock),
        peer_process(
            "FEATURE_PROGRAMMATIC.API_BACKEND_C116.shared_api",
            api_path,
            "--workbench-socket",
            workbench_path,
        ) as backend_process,
        peer_process(
            "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.shared_http_server",
            mcp_path,
            "--backend-socket",
            api_path,
        ) as process,
        server(create_app(str(mcp_path), str(api_path)), listener),
        httpx2.AsyncClient(
            base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=None
        ) as client,
    ):
        assert process.pid != os.getpid()
        assert backend_process.pid not in {os.getpid(), process.pid}
        health = await client.get("/anechoic/health")
        assert health.status_code == 200
        assert health.json()["state"] == "ready"
        browser = await client.post(
            "/",
            json={
                "name": "example",
                "arguments": {"project_root": "/project"},
                "session_id": None,
                "public_base_url": None,
            },
            headers={"X-Anechoic-Project-Instance": instance},
        )
        assert browser.json()["result"]["value"] == {"ok": True}
        async with (
            streamable_http_client(
                f"http://127.0.0.1:{port}/anechoic/mcp", http_client=client
            ) as streams,
            ClientSession(streams[0], streams[1]) as session,
        ):
            await session.initialize()
            assert [
                tool.name for tool in (await session.list_tools()).tools
            ] == ["example"]
            result = await session.call_tool(
                "example", {"project_root": "/project"}
            )
            assert result.structured_content == {"ok": True}
        assert ("POST", "/selection") in calls
        assert calls.count(("POST", "/")) == 2
        assert [(item["name"], item["arguments"]) for item in invocations] == [
            ("example", {"project_root": "/project"}),
            ("example", {"project_root": "/project"}),
        ]
        rejected = await client.post(
            "/",
            json={
                "name": "example",
                "arguments": {},
                "session_id": None,
                "public_base_url": None,
            },
            headers={"Origin": "http://evil.example"},
        )
        assert rejected.status_code == 403
        spoofed = await client.post(
            "/", json={}, headers={"Host": "anechoic-backend"}
        )
        assert spoofed.status_code == 421
        assert len(invocations) == 2


def test_stream_stops_writing_after_disconnect():
    async def check():
        first = asyncio.Event()
        known_closed = False
        finalized = asyncio.Event()
        writes = []

        class FastStream(httpx2.AsyncByteStream):
            async def __aiter__(self):
                for _ in range(100000):
                    yield b"x" * 64

            async def aclose(self):
                await asyncio.sleep(0)
                finalized.set()

        async def upstream(_request):
            return httpx2.Response(
                200,
                headers={"content-type": "application/x-ndjson"},
                stream=FastStream(),
            )

        async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(upstream), base_url="http://backend"
        ) as client:
            app = create_app("/unused", "/unused")
            app.state.clients = {"backend": client, "mcp": client}
            request_sent = False

            async def receive():
                nonlocal request_sent, known_closed
                if not request_sent:
                    request_sent = True
                    return {
                        "type": "http.request",
                        "body": b"{}",
                        "more_body": False,
                    }
                await first.wait()
                known_closed = True
                return {"type": "http.disconnect"}

            async def send(message):
                if message["type"] == "http.response.body" and message.get(
                    "body"
                ):
                    writes.append(known_closed)
                    first.set()

            scope = {
                "type": "http",
                "asgi": {"version": "3.0", "spec_version": "2.3"},
                "http_version": "1.1",
                "method": "POST",
                "scheme": "http",
                "path": "/anechoic/Example/api/run",
                "raw_path": b"/anechoic/Example/api/run",
                "query_string": b"",
                "headers": [(b"host", b"localhost:8092")],
                "server": ("localhost", 8092),
                "client": ("127.0.0.1", 1234),
            }
            await asyncio.wait_for(app(scope, receive, send), timeout=2)
        assert finalized.is_set()
        assert writes and not any(writes)

    asyncio.run(check())
