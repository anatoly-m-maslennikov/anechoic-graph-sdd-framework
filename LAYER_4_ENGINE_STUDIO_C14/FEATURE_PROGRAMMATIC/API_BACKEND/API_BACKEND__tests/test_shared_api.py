import asyncio

import httpx2

from FEATURE_PROGRAMMATIC.API_BACKEND.shared_api import create_app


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
