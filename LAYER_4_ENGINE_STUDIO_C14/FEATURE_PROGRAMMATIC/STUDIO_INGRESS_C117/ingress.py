"""Forward the public listener to the MCP and API processes."""

import asyncio
import argparse
import re
from contextlib import asynccontextmanager

import anyio
import httpx2
import uvicorn
from starlette.applications import Starlette
from starlette.responses import Response, StreamingResponse
from starlette.routing import Route

_HOP = frozenset(
    {
        b"connection",
        b"keep-alive",
        b"proxy-authenticate",
        b"proxy-authorization",
        b"te",
        b"trailer",
        b"transfer-encoding",
        b"upgrade",
    }
)
_PROJECT_API = re.compile(r"^/anechoic/[^/]+/api(?:/.*)?$")
_HOST = re.compile(r"(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?\Z")
_ORIGIN = re.compile(r"http://(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?\Z")


def _destination(path):
    if path in {"/anechoic/mcp", "/anechoic/health"}:
        return "mcp"
    if (
        path == "/"
        or path.startswith(("/anechoic/iwe-console/", "/anechoic/workbench/"))
        or _PROJECT_API.fullmatch(path)
    ):
        return "backend"
    return None


def _headers(headers):
    connection = set()
    for name, value in headers:
        if name.lower() == b"connection":
            connection.update(
                part.strip().lower() for part in value.split(b",")
            )
    return [
        (name, value)
        for name, value in headers
        if name.lower() not in _HOP | connection
    ]


def create_app(mcp_socket, backend_socket):
    @asynccontextmanager
    async def lifespan(app):
        async with (
            httpx2.AsyncClient(
                transport=httpx2.AsyncHTTPTransport(uds=mcp_socket),
                base_url="http://ingress",
                trust_env=False,
                timeout=None,
            ) as mcp,
            httpx2.AsyncClient(
                transport=httpx2.AsyncHTTPTransport(uds=backend_socket),
                base_url="http://ingress",
                trust_env=False,
                timeout=None,
            ) as backend,
        ):
            app.state.clients = {"mcp": mcp, "backend": backend}
            yield

    async def forward(request):
        hosts = request.headers.getlist("host")
        origins = request.headers.getlist("origin")
        if len(hosts) != 1 or not _HOST.fullmatch(hosts[0]):
            return Response(status_code=421)
        if origins and (
            len(origins) != 1 or not _ORIGIN.fullmatch(origins[0])
        ):
            return Response(status_code=403)
        destination = _destination(request.url.path)
        if destination is None:
            return Response(status_code=404)
        raw_path = request.scope.get("raw_path", request.url.path.encode())
        query = request.scope.get("query_string", b"")
        target = raw_path.decode("ascii") + (
            "?" + query.decode("ascii") if query else ""
        )
        client = request.app.state.clients[destination]
        try:
            upstream = client.build_request(
                request.method,
                target,
                headers=_headers(request.scope["headers"]),
                content=request.stream(),
            )
            response = await client.send(upstream, stream=True)
        except httpx2.HTTPError:
            return Response(status_code=502)

        async def body():
            try:
                async for chunk in response.aiter_raw():
                    yield chunk
                    await asyncio.sleep(0)
            finally:
                with anyio.CancelScope(shield=True):
                    await response.aclose()

        result = StreamingResponse(body(), status_code=response.status_code)
        result.raw_headers = _headers(response.headers.raw)
        return result

    return Starlette(
        lifespan=lifespan,
        routes=[
            Route(
                "/{path:path}",
                forward,
                methods=[
                    "GET",
                    "POST",
                    "DELETE",
                    "PUT",
                    "PATCH",
                    "OPTIONS",
                    "HEAD",
                ],
            )
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mcp-socket", required=True)
    parser.add_argument("--backend-socket", required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, required=True)
    args = parser.parse_args()
    uvicorn.run(
        create_app(args.mcp_socket, args.backend_socket),
        host=args.host,
        port=args.port,
        access_log=False,
    )


if __name__ == "__main__":
    main()
