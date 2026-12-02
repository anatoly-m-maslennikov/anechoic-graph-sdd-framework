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
