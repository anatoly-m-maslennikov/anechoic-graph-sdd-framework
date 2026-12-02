"""Shared host Streamable HTTP transport for multiple Project gateways."""

from __future__ import annotations

import argparse
from collections.abc import Mapping
from concurrent.futures import CancelledError as FutureCancelledError
from inspect import isawaitable
from pathlib import Path
from typing import Any, Callable

from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.health_page import (
    render_health_page,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.http_server import (
    _accepts_html,
    _private_sockets,
    streamable_app,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.mcp_startup_boundary import (
    exec_studio,
    http_log_config,
    run_startup,
    runtime_log_level,
    warning,
)

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.shared_backend import (
    SharedBackendGateway,
)


def _snapshot_failure() -> None:
    warning("shared_health_snapshot_unavailable")


async def _snapshot(gateway: Any) -> Mapping[str, Any]:
    """Read the already-published host frontier without probing a Project."""
    reader = getattr(gateway, "status", None)
    if not callable(reader):
        _snapshot_failure()
        return {}
    try:
        value = reader()
        if isawaitable(value):
            value = await value
    except FutureCancelledError:
        raise
    except Exception:
        _snapshot_failure()
        return {}
    if not isinstance(value, Mapping):
        _snapshot_failure()
        return {}
    return value


def _state(snapshot: Mapping[str, Any]) -> str:
    initialized = snapshot.get("initialized")
    if type(initialized) is not bool or not isinstance(
        snapshot.get("advertised_tools"), list
    ):
        return "unavailable"
    return "ready" if initialized else "pending"


async def health(request: Request, gateway: Any):
    """Serve one read-only host health snapshot."""
    snapshot = await _snapshot(gateway)
    state = _state(snapshot)
    status_code = 200 if state in {"ready", "pending"} else 503
    if not _accepts_html(request.headers.get("accept")):
        return JSONResponse({"state": state}, status_code=status_code)
    return HTMLResponse(
        render_health_page(snapshot, state=state, gateway=gateway),
        status_code=status_code,
        headers={"Cache-Control": "no-store"},
    )


def create_app(
    config: Any,
    *,
    gateway_factory: Callable[..., Any] = SharedBackendGateway,
    backend_socket=None,
):
    "Create one guarded host app; Project selection stays inside the router."
    gateway = (
        gateway_factory(config, backend_socket=backend_socket)
        if backend_socket
        else gateway_factory(config)
    )

    async def health_endpoint(request: Request):
        return await health(request, gateway)

    return streamable_app(
        gateway,
        health_endpoint,
        shared=True,
        mcp_only=backend_socket is not None,
    )


def _serve(args: argparse.Namespace) -> Any:
    if not args.socket:
        arguments = (
            ()
            if args.host_settings is None
            else ("--host-settings", args.host_settings)
        )
        return exec_studio(*arguments)
    import uvicorn

    _private_sockets(args.socket, args.backend_socket)
    app = create_app(args.host_settings, backend_socket=args.backend_socket)
    uvicorn.run(
        app,
        uds=args.socket,
        log_level=runtime_log_level().lower(),
        access_log=False,
        log_config=http_log_config(),
    )


def main(argv: list[str] | None = None) -> Any:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host-settings", type=Path)
    parser.add_argument("--socket")
    parser.add_argument("--backend-socket")
    args = parser.parse_args(argv)
    if bool(args.socket) != bool(args.backend_socket):
        parser.error("--socket and --backend-socket must be supplied together")
    return run_startup(
        lambda: _serve(args),
        operation="mcp_shared_http_startup",
    )


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = ["create_app", "health", "main"]
