"""Loopback-only Streamable HTTP transport for the MCP gateway."""

import argparse
import asyncio
from concurrent.futures import CancelledError as FutureCancelledError
from contextlib import asynccontextmanager
import os
from pathlib import Path
import re
import stat

from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.direct_gateway import (
    native_project_gateway,
    startup_selection,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.paths.paths__shared import (
    HEALTH_PATH,
    MCP_PATH,
)
from mcp.server.transport_security import TransportSecuritySettings
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.mcp_startup_boundary import (
    exec_project,
    http_log_config,
    run_startup,
    runtime_log_level,
    warning,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.transport_support__shared import (
    runtime_stack,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.transport_support__shared import (
    routes as tool_rest_routes,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.workbench_web import (
    routes as workbench_routes,
)

PATH = MCP_PATH
PORT = 8092
MAX_REQUEST_BODY_SIZE = 16 * 1024 * 1024
SECURITY = TransportSecuritySettings(
    enable_dns_rebinding_protection=True,
    allowed_hosts=["127.0.0.1:*", "localhost:*", "[::1]:*"],
    allowed_origins=[
        "http://127.0.0.1:*",
        "http://localhost:*",
        "http://[::1]:*",
    ],
)


class LoopbackGuard:
    "Apply loopback Host and Origin admission before the MCP ASGI application."

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request = Request(scope, receive)
        host = request.headers.get("host", "")
        origin = request.headers.get("origin")
        valid_host = re.fullmatch(
            r"(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?", host
        )
        valid_origin = origin is None or re.fullmatch(
            r"http://(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?", origin
        )
        if not valid_host:
            warning("http_host_rejected")
            await Response(status_code=421)(scope, receive, send)
            return
        if not valid_origin:
            warning("http_origin_rejected")
            await Response(status_code=403)(scope, receive, send)
            return
        await self.app(scope, receive, send)


def _accepts_html(value):
    "Honor explicit text/html only when its quality is not lower than JSON."
    if not isinstance(value, str):
        return False
    html_quality = None
    explicit_json_quality = None
    wildcard_quality = 0.0
    for item in value.split(","):
        parts = [part.strip() for part in item.split(";")]
        if not parts:
            continue
        quality = 1.0
        for parameter in parts[1:]:
            key, separator, raw = parameter.partition("=")
            if key.strip().lower() != "q" or not separator:
                continue
            try:
                quality = float(raw.strip())
            except ValueError:
                quality = 0.0
        media_type = parts[0].lower()
        if media_type == "text/html":
            html_quality = max(html_quality or 0.0, quality)
        elif media_type == "application/json":
            explicit_json_quality = max(explicit_json_quality or 0.0, quality)
        elif media_type == "*/*":
            wildcard_quality = max(wildcard_quality, quality)
    json_quality = (
        explicit_json_quality
        if explicit_json_quality is not None
        else wildcard_quality
    )
    return (
        html_quality is not None
        and 0.0 < html_quality <= 1.0
        and html_quality >= json_quality
    )


async def health(gateway):
    state = (
        "ready"
        if await asyncio.to_thread(lambda: gateway.ready)
        else "unavailable"
    )
    payload = {"state": state}
    observer = getattr(gateway, "health_observations", None)
    if observer is not None:
        try:
            observer.snapshot()
        except FutureCancelledError:
            raise
        except Exception:
            warning("health_observations_unavailable")
            payload.setdefault(
                "health_warning", "health observations unavailable"
            )
    return JSONResponse(
        payload, status_code=503 if state == "unavailable" else 200
    )


def create_app(
    root,
    *,
    selection=None,
    gateway_factory=None,
    control_root=None,
    runtime_gateway=None,
    mcp_only=False,
):
    if runtime_gateway is not None:
        gateway = runtime_gateway
    elif gateway_factory is not None:
        if selection is not None or not control_root:
            raise ValueError(
                "Injected gateway requires an explicit control root"
            )
        gateway = gateway_factory(root, control_root)
    else:
        selected = (
            selection
            if selection is not None
            else startup_selection(root, control_root)
        )
        gateway = native_project_gateway(root, selection=selected)

    async def readiness(_request):
        return await health(gateway)

    return streamable_app(gateway, readiness, mcp_only=mcp_only)


def streamable_app(gateway, health_endpoint, *, shared=False, mcp_only=False):
    app = gateway.build_server().streamable_http_app(
        streamable_http_path=PATH,
        transport_security=SECURITY,
        max_request_body_size=MAX_REQUEST_BODY_SIZE,
        host="127.0.0.1",
        custom_starlette_routes=[
            Route(HEALTH_PATH, health_endpoint),
            *([] if mcp_only else tool_rest_routes(gateway, shared=shared)),
            *([] if mcp_only else workbench_routes(gateway, shared=shared)),
        ],
    )
    inner_lifespan = app.router.lifespan_context

    @asynccontextmanager
    async def lifespan(application):
        async with inner_lifespan(application):
            started = False
            try:
                await gateway.initialize()
                started = True
                yield
            finally:
                if started or shared:
                    await gateway.close()

    app.router.lifespan_context = lifespan
    guarded = LoopbackGuard(app)
    guarded.gateway = gateway
    guarded.starlette_app = app
    return guarded


def _private_sockets(socket, backend):
    path, peer = Path(socket), Path(backend)
    parent = path.parent
    info = parent.stat()
    peer_info = peer.lstat()
    if (
        not path.is_absolute()
        or str(path) != socket
        or path.exists()
        or path.is_symlink()
        or parent.resolve(strict=True) != parent
        or parent.is_symlink()
        or info.st_uid != os.getuid()
        or stat.S_IMODE(info.st_mode) & 0o077
        or peer.parent != parent
        or peer_info.st_uid != os.getuid()
        or not stat.S_ISSOCK(peer_info.st_mode)
    ):
        raise ValueError("Private socket directory is unavailable or unsafe")


def _serve(args, *, gateway_factory=None):
    if args.socket:
        _private_sockets(args.socket, args.backend_socket)
    if not args.socket and (args.host != "0.0.0.0" or args.port != PORT):
        raise ValueError("HTTP MCP requires the container bind 0.0.0.0:8092")
    runtime_stack()
    if not args.socket and gateway_factory is None:
        return exec_project(args, "streamable-http")
    import uvicorn

    level = runtime_log_level().lower()
    if args.socket:
        from .shared_backend import PinnedBackendGateway

        gateway = PinnedBackendGateway(args.backend_socket)

        async def readiness(_request):
            try:
                status = await gateway.status()
                ready = status.get("initialized") is True
            except RuntimeError:
                ready = False
            return JSONResponse(
                {"state": "ready" if ready else "unavailable"},
                status_code=200 if ready else 503,
            )

        app = streamable_app(gateway, readiness, mcp_only=True)
    else:
        app = create_app(
            args.project_root,
            gateway_factory=gateway_factory,
            control_root=args.control_root,
        )
    uvicorn.run(
        app,
        **(
            {"uds": args.socket}
            if args.socket
            else {"host": args.host, "port": args.port}
        ),
        log_level=level,
        access_log=False,
        log_config=http_log_config(),
    )


def main(argv=None, *, gateway_factory=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--control-root")
    parser.add_argument("--instance-id")
    parser.add_argument("--host-project-root")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", default=PORT, type=int)
    parser.add_argument("--socket")
    parser.add_argument("--backend-socket")
    args = parser.parse_args(argv)
    if bool(args.socket) != bool(args.backend_socket):
        parser.error("--socket and --backend-socket must be supplied together")
    if not args.socket and args.project_root is None:
        parser.error("--project-root is required")
    if args.socket and gateway_factory is not None:
        parser.error("Private socket mode requires the native gateway")
    if gateway_factory is not None and (
        not args.control_root
        or args.instance_id is not None
        or args.host_project_root is not None
    ):
        parser.error(
            (
                "Native selection requires --control-root and derives its "
                "own instance identity"
            )
        )
    return run_startup(
        lambda: _serve(args, gateway_factory=gateway_factory),
        operation="mcp_http_startup",
    )


if __name__ == "__main__":
    raise SystemExit(main())
