"""Run local HTTP MCP with the Current runtime."""

import argparse
from pathlib import Path

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.mcp_startup_boundary import (
    exec_project,
    run_startup,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.transport_support__shared import (
    runtime_stack,
)


def _serve(args):
    runtime_stack()
    exec_project(
        args, "streamable-http", "--host", "127.0.0.1", "--port", args.port
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--port", required=True, type=int)
    parser.set_defaults(
        control_root=None, instance_id=None, host_project_root=None
    )
    args = parser.parse_args(argv)
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")
    return run_startup(lambda: _serve(args), operation="mcp_http_startup")


if __name__ == "__main__":
    raise SystemExit(main())
