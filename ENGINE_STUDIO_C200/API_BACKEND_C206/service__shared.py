"""Private HTTP surface for the Stage 1 Backend service slice."""

import json
from hmac import compare_digest

import httpx
from starlette.applications import Starlette
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from .mcp_query_delivery import QueryDeliveryError, deliver_mcp_result


def health_authorized(request, token):
    expected = ("Bearer " + token).encode("ascii")
    offered = request.headers.get("authorization", "").encode("latin-1")
    return compare_digest(expected, offered)


def create_app(launch_id, health_token, readiness_port=None):
    async def health(request):
        if not health_authorized(request, health_token):
            return JSONResponse({"error": "unauthorized"}, status_code=401)
        return JSONResponse({"ready": True, "launch_id": launch_id})

    routes = [Route("/health", health, methods=["GET"])]
    if readiness_port is not None:
        routes.extend(
            [
                Route(
                    "/project-readiness",
                    project_readiness_endpoint(readiness_port),
                    methods=["GET"],
                ),
                Route(
                    "/", forward_tools(readiness_port), methods=["GET", "POST"]
                ),
            ]
        )
    return Starlette(routes=routes)


def project_readiness_endpoint(port):
    async def readiness(request):
        headers = {"Authorization": request.headers.get("authorization", "")}
        async with httpx.AsyncClient(trust_env=False, timeout=None) as client:
            try:
                result = await client.get(
                    f"http://127.0.0.1:{port}/project-readiness",
                    params=request.url.query,
                    headers=headers,
                )
                return JSONResponse(
                    result.json(), status_code=result.status_code
                )
            except httpx.RequestError, ValueError:
                return JSONResponse(
                    {"error": "runtime_unavailable"}, status_code=503
                )

    return readiness


def forward_tools(port):
    async def tools(request):
        if request.method == "POST":
            body = bytearray()
            async for chunk in request.stream():
                body.extend(chunk)
                if len(body) > 32 * 1024:
                    return JSONResponse(
                        {"error": "invalid_input"}, status_code=400
                    )
        else:
            body = None
        headers = {
            "Authorization": request.headers.get("authorization", ""),
            "Content-Type": "application/json",
        }
        async with httpx.AsyncClient(trust_env=False, timeout=None) as client:
            try:
                reply = await client.request(
                    request.method,
                    f"http://127.0.0.1:{port}/",
                    params=request.url.query,
                    headers=headers,
                    content=bytes(body) if body is not None else None,
                )
            except httpx.RequestError:
                return JSONResponse(
                    {"error": "outcome_unknown"}, status_code=502
                )
        if request.method != "POST":
            return Response(
                reply.content,
                status_code=reply.status_code,
                media_type="application/json",
            )
        exchange = None
        try:
            if not isinstance(body, bytearray):
                raise TypeError("missing invocation body")
            invocation = json.loads(body)
            exchange = invocation.get("exchange_id")
            payload = reply.json()
            if invocation.get("name") != "query_run":
                return JSONResponse(payload, status_code=reply.status_code)
            if reply.status_code != 200:
                payload.pop("_selected_project", None)
                return JSONResponse(payload, status_code=reply.status_code)
            if (
                payload.get("exchange_id") != invocation.get("exchange_id")
                or not isinstance(payload.get("result"), dict)
            ):
                raise QueryDeliveryError("uncorrelated query response")
            result = deliver_mcp_result(
                invocation["exchange_id"],
                payload["result"],
                payload.get("_selected_project"),
            )
        except (AttributeError, KeyError, TypeError, ValueError, QueryDeliveryError):
            return JSONResponse(
                {"error": "delivery", "exchange_id": exchange}, status_code=422
            )
        return JSONResponse(
            {"exchange_id": invocation["exchange_id"], "result": result}
        )

    return tools
