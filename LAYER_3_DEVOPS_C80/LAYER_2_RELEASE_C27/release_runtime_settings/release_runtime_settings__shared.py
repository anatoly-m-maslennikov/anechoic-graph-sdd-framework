"""Read the Studio timeout values through the existing settings command."""

from functools import lru_cache
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys


_ROOT = Path(__file__).resolve().parents[3]
_SETTINGS = (
    _ROOT
    / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS"
    / "ADAPTERS_C30/container_settings_cli.py"
)
_CANONICAL_FILENAME = ".anechoic_global_runtime_settings.toml"


@lru_cache(maxsize=1)
def _timeouts(root: Path, *, canonical_only: bool) -> dict[str, float | None]:
    command = [
        sys.executable,
        "-I",
        "-B",
        str(_SETTINGS),
        "timeouts",
        str(root),
    ]
    if canonical_only:
        command.extend(["--filename", _CANONICAL_FILENAME])
    result = subprocess.run(
        command,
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
    mounted_startup = os.environ.get("ANECHOIC_MOUNTED_STARTUP") == "1"
    configured_root = os.environ.get("ANECHOIC_PROJECT_ROOT")
    if mounted_startup and configured_root is None:
        configured_root = os.environ.get("ANECHOIC_PROJECTS_ROOT")
    root = mounted_folder or Path(configured_root or _ROOT)
    if mounted_startup:
        root = retention_settings_root(root)
    values = _timeouts(root, canonical_only=mounted_startup)
    if name not in values:
        raise ValueError(f"Unknown runtime timeout: {name}")
    return values[name]


def _docker_observation(root, *arguments):
    result = subprocess.run(
        ("docker", *arguments),
        cwd=root,
        capture_output=True,
        text=True,
        timeout=runtime_timeout("request"),
        check=False,
    )
    if result.returncode or len(result.stdout) > 1_048_576:
        raise ValueError("Unable to verify the mounted runtime")
    return result.stdout


def _matching_mount(row, project_root):
    config = row["Config"]
    env = dict(item.split("=", 1) for item in config["Env"] if "=" in item)
    if (
        row["State"]["Running"] is not True
        or env.get("ANECHOIC_MOUNTED_STARTUP") != "1"
    ):
        return None
    mounted = Path(env.get("ANECHOIC_PROJECTS_ROOT", ""))
    if mounted == project_root or not project_root.is_relative_to(mounted):
        return None
    mounted = _validated_mount(project_root, mounted)
    identity = sha256(
        f"{mounted / _CANONICAL_FILENAME}\0{mounted}".encode("utf-8")
    ).hexdigest()
    labels = config["Labels"]
    if (
        env.get("ANECHOIC_SHARED_RUNTIME_ID") != identity
        or labels.get("com.docker.compose.project")
        != f"anechoic-shared-{identity[:16]}"
        or labels.get("com.docker.compose.service") != "shared-mcp"
        or [
            (entry["Source"], entry["Destination"], entry.get("RW"))
            for entry in row["Mounts"]
            if entry["Type"] == "bind"
        ]
        != [(str(mounted), str(mounted), True)]
    ):
        raise ValueError("Mounted runtime identity or bind does not match")
    return mounted


def _discover_mounted_root(project_root):
    identifiers = _docker_observation(
        project_root,
        "ps",
        "--no-trunc",
        "--format",
        "{{.ID}}",
        "--filter",
        "label=com.docker.compose.service=shared-mcp",
    ).split()
    if not identifiers:
        return None
    if any(
        re.fullmatch(r"[0-9a-f]{64}", value) is None for value in identifiers
    ):
        raise ValueError("Invalid mounted runtime container ID")
    rows = _docker_observation(
        project_root, "container", "inspect", *identifiers
    )
    try:
        observations = json.loads(rows)
        if sorted(row["Id"] for row in observations) != sorted(identifiers):
            raise ValueError("Mounted runtime observation changed")
        roots = {
            mount
            for row in observations
            if (mount := _matching_mount(row, project_root)) is not None
        }
    except (KeyError, TypeError, AttributeError) as error:
        raise ValueError("Invalid mounted runtime observation") from error
    if len(roots) > 1:
        raise ValueError("Multiple mounted runtimes admit the release Project")
    return next(iter(roots), None)


def retention_settings_root(
    project_root: Path, recorded_root: str | None = None, *, discover=False
) -> Path:
    chosen = recorded_root
    if chosen is None and os.environ.get("ANECHOIC_MOUNTED_STARTUP") == "1":
        chosen = os.environ.get("ANECHOIC_PROJECTS_ROOT")
        if not chosen:
            raise ValueError("Mounted runtime settings root is unavailable")
    if chosen is not None:
        return _validated_mount(project_root, Path(chosen))
    mounted = _discover_mounted_root(project_root) if discover else None
    return mounted if mounted is not None else project_root


def _validated_mount(project_root, mounted):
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
            _CANONICAL_FILENAME,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise ValueError(result.stderr.strip() or "Invalid retention settings")
    return json.loads(result.stdout)
