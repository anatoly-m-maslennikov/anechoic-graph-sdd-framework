"""Foreground services with immutable code and explicit runtime-only state."""

from concurrent.futures import CancelledError
import json
import os
from pathlib import Path
import sys

PROJECT_ROOT = Path("/project")
ENGINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ENGINE))

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.FEATURE_MCP__shared import (  # noqa: E402
    ExplicitStartupFailure,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.docker.\
    shared_support.shared_support__shared import (  # noqa: E402
    direct_log_level,
    load_host_runtime_settings,
)  # fmt: skip

RUNTIME_MODES = frozenset({"mcp", "mcp-http", "shared-mcp"})


def _process_failure(mode, error):
    if mode not in RUNTIME_MODES:
        code, severity = "invalid_runtime_mode", "WARNING"
    elif isinstance(error, ExplicitStartupFailure):
        code, severity = error.code, "ERROR"
    else:
        code, severity = "internal_failure", "WARNING"
    try:
        print(
            json.dumps(
                {"error": code, "severity": severity}, separators=(",", ":")
            ),
            file=sys.stderr,
        )
    except Exception:
        pass
    return 1


def _shared_mcp_command():
    settings = os.environ.get("ANECHOIC_HOST_SETTINGS")
    mounted = os.environ.get("ANECHOIC_MOUNTED_STARTUP") == "1"
    if mounted:
        if settings or not os.environ.get("ANECHOIC_PROJECTS_ROOT"):
            raise ExplicitStartupFailure("shared_host_settings_invalid")
    elif not settings:
        raise ExplicitStartupFailure("shared_host_settings_unavailable")
    command = [
        sys.executable,
        "-B",
        "-P",
        "-m",
        "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.shared_http_server",
    ]
    return command + (["--host-settings", settings] if settings else [])


def _project_mcp_command(mode):
    command = [
        sys.executable,
        "-B",
        "-P",
        "-m",
        "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.server",
        "--project-root",
        str(PROJECT_ROOT),
    ]
    if mode == "mcp-http":
        command += ["--transport", "streamable-http"]
    for flag, key in (
        ("--control-root", "ANECHOIC_CONTROL_ROOT"),
        ("--instance-id", "ANECHOIC_PROJECT_INSTANCE_ID"),
        ("--host-project-root", "ANECHOIC_HOST_PROJECT_ROOT"),
    ):
        if key in os.environ:
            command += [flag, os.environ[key]]
    return command


def _exec_service(mode):
    if mode not in RUNTIME_MODES:
        raise ValueError("unsupported runtime mode")
    if os.environ.get("ANECHOIC_RUNTIME_STACK", "current") != "current":
        raise ExplicitStartupFailure("invalid_runtime_stack")
    command = (
        _shared_mcp_command()
        if mode == "shared-mcp"
        else _project_mcp_command(mode)
    )
    environment = {
        **{k: v for k, v in os.environ.items() if k != "PYTHONHOME"},
        "PYTHONPATH": str(ENGINE),
    }
    mounted_folder = (
        os.environ["ANECHOIC_PROJECTS_ROOT"]
        if mode == "shared-mcp"
        and os.environ.get("ANECHOIC_MOUNTED_STARTUP") == "1"
        else None
    )
    try:
        if mounted_folder is None:
            environment["ANECHOIC_LOG_LEVEL"] = direct_log_level()
        else:
            settings = load_host_runtime_settings(
                None, base=ENGINE, mounted_folder=mounted_folder
            )
            environment["ANECHOIC_LOG_LEVEL"] = (
                settings.log_level if settings is not None else "INFO"
            )
    except (OSError, ValueError) as error:
        code = (
            "shared_host_settings_invalid"
            if mounted_folder is not None
            else "invalid_log_level"
        )
        raise ExplicitStartupFailure(code) from error
    try:
        os.execve(sys.executable, command, environment)
    except OSError as error:
        raise ExplicitStartupFailure("service_start_failed") from error


def _dispatch(mode):
    return _exec_service(mode)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""

    try:
        return _dispatch(mode) or 0
    except CancelledError:
        raise
    except Exception as error:
        return _process_failure(mode, error)


if __name__ == "__main__":
    raise SystemExit(main())
