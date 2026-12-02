"""MCP entry point for the native Workbench gateway."""

from __future__ import annotations

import argparse
from contextlib import redirect_stdout
import sys

from mcp.server.stdio import stdio_server
import asyncio
import os
from pathlib import Path

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.mcp_startup_boundary import (
    exec_project,
    run_startup,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.transport_support__shared import (
    runtime_stack,
)


def _serve_stdio(args, *, gateway_factory=None):
    if gateway_factory is not None:
        asyncio.run(
            gateway_factory(args.project_root, args.control_root).serve()
        )
        return
    runtime_stack()
    os.environ.setdefault("ANECHOIC_RUNTIME_PROFILE", "host-test")
    if args.backend_socket:
        asyncio.run(_stdio_transport(args.backend_socket))
    else:
        exec_project(args, "stdio")


async def _stdio_transport(backend_socket):
    from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.shared_backend import (
        PinnedBackendGateway,
    )

    gateway = PinnedBackendGateway(backend_socket)
    async with stdio_server() as streams:
        with redirect_stdout(sys.stderr):
            try:
                await gateway.initialize()
                server = gateway.build_server()
                await server.run(
                    *streams, server.create_initialization_options()
                )
            finally:
                await gateway.close()


def main(argv=None, *, gateway_factory=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--backend-socket", help=argparse.SUPPRESS)
    parser.add_argument("--control-root")
    parser.add_argument("--instance-id")
    parser.add_argument("--host-project-root")
    parser.add_argument(
        "--transport", choices=("stdio", "streamable-http"), default="stdio"
    )
    args = parser.parse_args(argv)
    if args.backend_socket is None and args.project_root is None:
        parser.error("--project-root is required")
    if args.backend_socket and args.transport != "stdio":
        parser.error("Private stdio requires --transport stdio")
    if gateway_factory is not None and (
        not args.control_root
        or args.instance_id is not None
        or args.host_project_root is not None
    ):
        parser.error(
            (
                "Native selection requires --control-root and derives its own "
                "instance identity"
            )
        )
    if args.transport == "stdio":
        return run_startup(
            lambda: _serve_stdio(args, gateway_factory=gateway_factory),
            operation="mcp_stdio_startup",
        )
    else:
        from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.gateway__shared import (
            main as serve_http,
        )

        http_argv = ["--project-root", str(args.project_root)]
        for flag, value in (
            ("--control-root", args.control_root),
            ("--instance-id", args.instance_id),
            ("--host-project-root", args.host_project_root),
        ):
            if value is not None:
                http_argv += [flag, value]
        if gateway_factory is not None:
            return serve_http(http_argv, gateway_factory=gateway_factory)
        return serve_http(http_argv)


if __name__ == "__main__":
    raise SystemExit(main())
