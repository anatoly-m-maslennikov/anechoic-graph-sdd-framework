"""Read the target mount settings for Local Release."""

import json
import subprocess
import sys
from pathlib import Path

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
)

_SETTINGS_CLI = (
    Path(__file__).resolve().parents[3]
    / "LAYER_4_ENGINE_STUDIO_C14"
    / "FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30"
    / "container_settings_cli.py"
)


def container_settings(root, values=None):
    command = "read" if values is None else "create"
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                str(_SETTINGS_CLI),
                command,
                str(root),
            ],
            input=None if values is None else json.dumps(values),
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        if result.returncode == 3:
            raise FileExistsError("container settings already exist")
        if result.returncode:
            raise ValueError("container settings invalid")
        settings = json.loads(result.stdout)
        if settings is not None and not isinstance(settings, dict):
            raise ValueError("container settings response invalid")
        if command == "create" and settings is None:
            raise ValueError("container settings response invalid")
        return settings
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        if isinstance(error, FileExistsError):
            raise
        raise LocalReleaseError(
            "local-release-container-settings-invalid"
        ) from error


def project_port(root, selection):
    try:
        config = container_settings(root)
        if config is not None:
            if config["mode"] != "project" or (
                config["control_root"] is not None
                and config["control_root"]
                != selection.control_relative.as_posix()
            ):
                raise ValueError(
                    "Project release settings do not match selection"
                )
            return config["http_port"]
        settings = selection.parameters.get("project_mcp")
        port = (
            settings.get("http_port") if isinstance(settings, dict) else None
        )
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("invalid port")
        return port
    except (OSError, ValueError) as error:
        raise LocalReleaseError(
            "local-release-production-port-invalid"
        ) from error
