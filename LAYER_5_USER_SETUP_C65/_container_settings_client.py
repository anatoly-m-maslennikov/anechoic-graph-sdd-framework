"""Access the isolated mounted container settings command."""

import json
from pathlib import Path
import subprocess
import sys

_CONTAINER_CLI = (
    Path(__file__).resolve().parents[1]
    / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS"
    / "ADAPTERS_C30/container_settings_cli.py"
)


sys.path.insert(0, str(_CONTAINER_CLI.parents[3]))
from runtime_settings_CS7.runtime_settings_CS7__public import (  # noqa: E402
    CONTAINER_SETTINGS_FILENAME as CONTAINER_SETTINGS_FILENAME,
    MOUNTED_SETTINGS_NAMES as MOUNTED_SETTINGS_NAMES,
    mounted_settings_path as mounted_settings_path,
    runtime_timeout as runtime_timeout,
)


def _container_cli(
    action: str, root: Path, values: dict | None = None, *, filename=None
):
    command = [sys.executable, "-I", "-B", str(_CONTAINER_CLI), action, str(root)]
    if filename is not None:
        command += ["--filename", filename]
    result = subprocess.run(
        command,
        input=json.dumps(values) if values is not None else None,
        text=True,
        capture_output=True,
        check=False,
    )
    if result.returncode == 3:
        raise FileExistsError(root / CONTAINER_SETTINGS_FILENAME)
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Invalid container settings")
    try:
        document = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise ValueError("Invalid container settings response") from error
    if document is not None and not isinstance(document, dict):
        raise ValueError("Invalid container settings response")
    if action == "create" and document is None:
        raise ValueError("Invalid container settings response")
    return document
