"""Read the Studio timeout values through the existing settings command."""

from functools import lru_cache
import json
import os
from pathlib import Path
import subprocess
import sys


_ROOT = Path(__file__).resolve().parents[3]
_SETTINGS = (
    _ROOT
    / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS"
    / "ADAPTERS_C30/container_settings_cli.py"
)


@lru_cache(maxsize=1)
def _timeouts(root: Path) -> dict[str, float | None]:
    result = subprocess.run(
        [sys.executable, "-I", "-B", str(_SETTINGS), "timeouts", str(root)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Invalid runtime settings")
    return json.loads(result.stdout)


def runtime_timeout(
    name: str, *, mounted_folder: Path | None = None
) -> float | None:
    root = mounted_folder or Path(
        os.environ.get("ANECHOIC_PROJECT_ROOT", _ROOT)
    )
    values = _timeouts(root)
    if name not in values:
        raise ValueError(f"Unknown runtime timeout: {name}")
    return values[name]


def retention_settings_root(
    project_root: Path, recorded_root: str | None = None
) -> Path:
    chosen = recorded_root
    if chosen is None and os.environ.get("ANECHOIC_MOUNTED_STARTUP") == "1":
        chosen = os.environ.get("ANECHOIC_PROJECTS_ROOT")
        if not chosen:
            raise ValueError("Mounted runtime settings root is unavailable")
    if chosen is None:
        return project_root
    mounted = Path(chosen)
    if (
        not mounted.is_absolute()
        or mounted == Path(mounted.anchor)
        or mounted.resolve(strict=True) != mounted
        or not mounted.is_dir()
        or not project_root.is_relative_to(mounted)
    ):
        raise ValueError("Invalid mounted runtime settings root")
    return mounted


def runtime_retention(
    project_root: Path, *, recorded_root: str | None = None
) -> dict[str, int]:
    filename = ".anechoic_global_runtime_settings.toml"
    mounted = retention_settings_root(project_root, recorded_root)
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-B",
            str(_SETTINGS),
            "retention",
            str(mounted),
            "--filename",
            filename,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Invalid retention settings")
    return json.loads(result.stdout)
