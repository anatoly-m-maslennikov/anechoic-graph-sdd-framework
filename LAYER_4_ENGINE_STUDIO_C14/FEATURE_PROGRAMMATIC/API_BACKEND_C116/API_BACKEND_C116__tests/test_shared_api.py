import asyncio

import httpx2

from FEATURE_PROGRAMMATIC.API_BACKEND_C116.API_BACKEND_C116__shared import (
    create_app,
)


INSTANCE = "a" * 64
BODY = {
    "name": "query_run",
    "arguments": {"project_root": "/project", "sql": "select 1"},
    "session_id": None,
    "public_base_url": None,
}


def test_receipt_and_envelope_fail_closed():
    async def check():
        project = {"prefix": "AN", "instance_id": INSTANCE}
        response = {
            "result": {"value": {"rows": [[1]]}, "text": None},
            "project": project,
        }
        sent = []

        async def peer(request):
            sent.append(request)
            return httpx2.Response(200, json=response)

        app = create_app("/unused")
        async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(peer), base_url="http://workbench"
        ) as upstream:
            app.state.peer = upstream
            async with httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=app),
                base_url="http://localhost:8092",
            ) as public:
                headers = {"X-Anechoic-Project-Instance": INSTANCE}
                result = await public.post("/", json=BODY, headers=headers)
                assert result.json() == response
                project["instance_id"] = "b" * 64
                mismatch = await public.post("/", json=BODY, headers=headers)
                assert mismatch.status_code == 502
                assert (
                    mismatch.json()["error"]["code"]
                    == "project_receipt_mismatch"
                )
                response.clear()
                response["unexpected"] = True
                invalid = await public.post("/", json=BODY, headers=headers)
                assert invalid.status_code == 503
                assert (
                    invalid.json()["error"]["code"] == "shared_gateway_failure"
                )
                before = len(sent)
                forbidden = await public.post(
                    "/", json=BODY, headers={"Origin": "http://evil.test"}
                )
                assert forbidden.status_code == 403
                assert len(sent) == before

    asyncio.run(check())


def test_frontend_receives_pinned_project_instance(tmp_path):
    async def check():
        (tmp_path / "index.html").write_text(
            "<html><head></head><body></body></html>"
        )

        async def peer(request):
            assert request.url.path == "/selection"
            return httpx2.Response(
                200,
                json={
                    "result": {"project_name": "demo", "instance_id": INSTANCE}
                },
            )

        app = create_app("/unused", frontend=tmp_path)
        async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(peer), base_url="http://workbench"
        ) as upstream:
            app.state.peer = upstream
            async with httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=app),
                base_url="http://localhost:8092",
            ) as public:
                page = await public.get(
                    "/anechoic/iwe-console/demo",
                    params={"project_root": "/project"},
                )
                assert page.status_code == 200
                assert f'content="{INSTANCE}"' in page.text
                assert page.headers["cache-control"] == "no-store"
                assert (
                    await public.get("/anechoic/iwe-console/other")
                ).status_code == 404

    asyncio.run(check())


def test_browser_and_mcp_backend_calls_share_refusal():
    async def check():
        failure = {
            "error": {
                "code": "tool_unavailable",
                "message": "Unknown Tool",
                "scope": "tool",
                "tool_result": {
                    "outcome": "rejected",
                    "diagnostics": ["Unknown Tool"],
                },
            },
            "project": None,
        }
        calls = []

        async def peer(request):
            calls.append(
                (request.method, request.url.path, await request.aread())
            )
            return httpx2.Response(200, json=failure)

        app = create_app("/unused")
        async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(peer), base_url="http://workbench"
        ) as upstream:
            app.state.peer = upstream
            async with (
                httpx2.AsyncClient(
                    transport=httpx2.ASGITransport(app=app),
                    base_url="http://localhost:8092",
                ) as browser,
                httpx2.AsyncClient(
                    transport=httpx2.ASGITransport(app=app),
                    base_url="http://anechoic-backend",
                ) as mcp,
            ):
                headers = {"X-Anechoic-Project-Instance": INSTANCE}
                one = await browser.post("/", json=BODY, headers=headers)
                two = await mcp.post("/", json=BODY, headers=headers)
                assert one.json() == two.json() == failure
                assert [(method, path) for method, path, _ in calls] == [
                    ("POST", "/"),
                    ("POST", "/"),
                ]

    asyncio.run(check())


def test_direct_atom_tool_uses_a_held_workbench_lease():
    import json
    from unittest.mock import AsyncMock, patch

    async def check():
        project = {"prefix": "AN", "instance_id": INSTANCE}
        context = {
            "instance_id": INSTANCE,
            "database_socket": "/private/tmp/db.sock",
            "binding": {
                "root": "/project",
                "control_root": "/project/.anechoic",
                "manifest_path": "/project/.anechoic/AN-S-1.md",
                "project_prefix": "AN",
                "manifest_sha256": "b" * 64,
            },
        }
        calls = []

        async def peer(request):
            calls.append((request.method, request.url.path))
            assert request.url.path == "/lifecycle-lease"
            return httpx2.Response(
                200,
                content=(
                    json.dumps({"result": context, "project": project}) + "\n"
                ).encode(),
                headers={"content-type": "application/x-ndjson"},
            )

        app = create_app("/unused")
        tool = AsyncMock(
            return_value={
                "result": {"value": {"status": "completed"}, "text": None}
            }
        )
        body = {
            **BODY,
            "name": "atom_lifecycle_change_atom_status",
            "arguments": {
                "project_root": "/project",
                "atom_id": "AN-T-1",
                "target_status": "done",
            },
        }
        async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(peer), base_url="http://workbench"
        ) as upstream:
            app.state.peer = upstream
            async with httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=app),
                base_url="http://localhost:8092",
            ) as browser:
                with patch(
                    "FEATURE_PROGRAMMATIC.API_BACKEND_C116.shared_api.invoke_lifecycle",
                    tool,
                ):
                    response = await browser.post(
                        "/",
                        json=body,
                        headers={"X-Anechoic-Project-Instance": INSTANCE},
                    )
                    context["binding"]["manifest_path"] = "/project/../outside"
                    invalid = await browser.post(
                        "/",
                        json=body,
                        headers={"X-Anechoic-Project-Instance": INSTANCE},
                    )
                    assert invalid.status_code == 503
        assert response.json() == {
            "result": {"value": {"status": "completed"}, "text": None},
            "project": project,
        }
        assert calls == [("POST", "/lifecycle-lease")] * 2
        context["binding"]["manifest_path"] = "/project/.anechoic/AN-S-1.md"
        tool.assert_awaited_once_with(
            "atom_lifecycle_change_atom_status",
            {"atom_id": "AN-T-1", "target_status": "done"},
            "/private/tmp/db.sock",
            context["binding"],
            INSTANCE,
        )

    asyncio.run(check())


def test_compatibility_routes_use_the_same_backend_tool_contract(tmp_path):
    import json

    async def check():
        sent = []
        (tmp_path / "index.html").write_text("<html><head></head></html>")

        async def peer(request):
            if request.url.path == "/selection":
                return httpx2.Response(
                    200,
                    json={
                        "result": {
                            "project_name": "demo",
                            "instance_id": INSTANCE,
                        }
                    },
                )
            sent.append(json.loads(await request.aread()))
            if request.headers.get("accept") == "application/x-ndjson":
                frames = [
                    {
                        "type": "project",
                        "project": {"prefix": "AN", "instance_id": INSTANCE},
                    },
                    {
                        "type": "columns",
                        "columns": [{"name": "value", "type": "INTEGER"}],
                    },
                    {"type": "row", "values": [1]},
                    {"type": "done", "row_count": 1},
                ]
                return httpx2.Response(
                    200,
                    headers={"content-type": "application/x-ndjson"},
                    content="".join(
                        json.dumps(frame) + "\n" for frame in frames
                    ).encode(),
                )
            return httpx2.Response(
                200,
                json={
                    "result": {"value": {"rows": [[1]]}, "text": None},
                    "project": {"prefix": "AN", "instance_id": INSTANCE},
                },
            )

        app = create_app("/unused", frontend=tmp_path)
        async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(peer), base_url="http://workbench"
        ) as upstream:
            app.state.peer = upstream
            async with httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=app),
                base_url="http://localhost:8092",
            ) as client:
                result = await client.post(
                    "/anechoic/demo/api/run",
                    json={"project_root": "/project", "sql": "select 1"},
                )
                frames = [
                    json.loads(line) for line in result.text.splitlines()
                ]
                assert [frame["type"] for frame in frames] == [
                    "columns",
                    "row",
                    "done",
                ]
                assert frames[1]["values"] == [1]
                assert sent[-1]["name"] == "query_run"
                assert sent[-1]["arguments"] == {
                    "project_root": "/project",
                    "sql": "select 1",
                    "result_delivery": "inline",
                }
                interface = await client.post(
                    "/anechoic/demo/api/interface",
                    json={
                        "operation": "query_schema",
                        "arguments": {},
                        "project_root": "/project",
                    },
                )
                assert interface.json() == {"rows": [[1]]}
                assert sent[-1]["name"] == "query_schema"
                denied = await client.post(
                    "/anechoic/demo/api/interface",
                    json={},
                    headers={"Origin": "http://evil.test"},
                )
                assert denied.status_code == 403

    asyncio.run(check())


def test_pinned_mcp_keeps_private_tool_body_capacity():
    async def check():
        app = create_app("/unused", pinned=True)
        calls = []

        async def peer(request):
            calls.append(await request.aread())
            return httpx2.Response(
                200,
                json={
                    "result": {"value": {}, "text": None},
                    "project": {"prefix": "AN", "instance_id": INSTANCE},
                },
            )

        body = BODY | {"arguments": {"sql": "x" * 65536}}
        async with (
            httpx2.AsyncClient(
                transport=httpx2.MockTransport(peer),
                base_url="http://workbench",
            ) as upstream,
            httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=app)
            ) as client,
        ):
            app.state.peer = upstream
            public = await client.post("http://localhost:8092/", json=body)
            private = await client.post("http://anechoic-backend/", json=body)
        assert public.json()["error"]["code"] == "invalid_tool_request"
        assert private.json()["result"]["value"] == {}
        assert len(calls) == 1 and len(calls[0]) > 65536

    asyncio.run(check())


def test_stream_checks_project_and_does_not_invent_terminal():
    import json

    async def check():
        project = {"prefix": "AN", "instance_id": "b" * 64}
        frames = [
            {"type": "project", "project": project},
            {"type": "columns", "columns": [{"name": "v", "type": "INTEGER"}]},
            {"type": "row", "values": [1]},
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

        app = create_app("/unused")
        async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(peer), base_url="http://workbench"
        ) as upstream:
            app.state.peer = upstream
            async with httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=app),
                base_url="http://localhost:8092",
            ) as client:
                headers = {
                    "X-Anechoic-Project-Instance": INSTANCE,
                    "accept": "application/x-ndjson",
                }
                mismatch = await client.post("/", json=BODY, headers=headers)
                values = [
                    json.loads(line) for line in mismatch.text.splitlines()
                ]
                assert [frame["type"] for frame in values] == ["error"]
                project["instance_id"] = INSTANCE
                partial = await client.post("/", json=BODY, headers=headers)
                values = [
                    json.loads(line) for line in partial.text.splitlines()
                ]
                assert [frame["type"] for frame in values] == [
                    "columns",
                    "row",
                    "error",
                ]
                assert all(frame["type"] != "done" for frame in values)

    asyncio.run(check())


def test_stream_preserves_nanosecond_timestamp_text():
    import json

    async def check():
        stamp = "2025-01-02T03:04:05.123456789"
        frames = [
            {
                "type": "project",
                "project": {"prefix": "AN", "instance_id": INSTANCE},
            },
            {
                "type": "columns",
                "columns": [{"name": "t", "type": "TIMESTAMP_NS"}],
            },
            {"type": "row", "values": [stamp]},
            {"type": "done", "row_count": 1},
        ]

        async def peer(_request):
            return httpx2.Response(
                200,
                headers={"content-type": "application/x-ndjson"},
                content="".join(
                    json.dumps(frame) + "\n" for frame in frames
                ).encode(),
            )

        app = create_app("/unused")
        async with httpx2.AsyncClient(
            transport=httpx2.MockTransport(peer), base_url="http://workbench"
        ) as upstream:
            app.state.peer = upstream
            async with httpx2.AsyncClient(
                transport=httpx2.ASGITransport(app=app),
                base_url="http://localhost:8092",
            ) as client:
                response = await client.post(
                    "/",
                    json=BODY,
                    headers={
                        "X-Anechoic-Project-Instance": INSTANCE,
                        "accept": "application/x-ndjson",
                    },
                )
        result = [json.loads(line) for line in response.text.splitlines()]
        assert result[1]["values"] == [stamp]
        assert result[-1] == {"type": "done", "row_count": 1}

    asyncio.run(check())
