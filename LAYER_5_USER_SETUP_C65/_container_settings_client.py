"""Access Studio's mounted settings command."""

import json
from pathlib import Path
import subprocess
import sys


CONTAINER_SETTINGS_FILENAME = ".anechoic_runtime_config.toml"
_CLI = (
    Path(__file__).resolve().parents[1]
    / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS"
    / "ADAPTERS_C30/container_settings_cli.py"
)


def container_settings(action, root, values=None):
    result = subprocess.run(
        (sys.executable, "-I", "-B", str(_CLI), action, str(root)),
        input=json.dumps(values) if values is not None else None,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if result.returncode == 3:
        raise FileExistsError(root / CONTAINER_SETTINGS_FILENAME)
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Invalid container settings")
    document = json.loads(result.stdout)
    if not isinstance(document, dict) and (
        document is not None or action != "read"
    ):
        raise ValueError("Invalid container settings response")
    return document
