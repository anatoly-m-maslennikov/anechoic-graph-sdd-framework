"""Access the isolated mounted container settings command."""

from functools import lru_cache
import json
from pathlib import Path
import subprocess
import sys

_ROOT = Path(__file__).resolve().parents[1]
_CONTAINER_CLI = (
    _ROOT
    / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS"
    / "ADAPTERS_C30/container_settings_cli.py"
)
CONTAINER_SETTINGS_FILENAME = ".anechoic_global_runtime_settings.toml"
MOUNTED_SETTINGS_NAMES = (
    CONTAINER_SETTINGS_FILENAME,
    ".anechoic_runtime_config.toml",
)


def mounted_settings_path(root: Path) -> Path:
    for name in MOUNTED_SETTINGS_NAMES:
        path = root / name
        if path.exists() or path.is_symlink():
            return path
    return root / CONTAINER_SETTINGS_FILENAME


@lru_cache(maxsize=1)
def _timeouts(root: Path | None) -> dict:
    return _container_cli("timeouts", root)


def runtime_timeout(
    name: str, *, mounted_folder: Path | None = None
) -> float | None:
    values = _timeouts(mounted_folder)
    if name not in values:
        raise ValueError(f"Unknown runtime timeout: {name}")
    return values[name]


def _container_cli(
    action: str, root: Path, values: dict | None = None, *, filename=None
):
    command = [sys.executable, "-I", "-B", str(_CONTAINER_CLI), action]
    if root is not None:
        command.append(str(root))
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
    if action in {"create", "timeouts"} and document is None:
        raise ValueError("Invalid container settings response")
    return document
