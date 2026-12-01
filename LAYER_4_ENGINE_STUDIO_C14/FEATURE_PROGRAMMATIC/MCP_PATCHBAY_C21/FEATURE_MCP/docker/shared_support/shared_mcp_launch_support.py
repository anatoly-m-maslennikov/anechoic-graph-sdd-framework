"Validation, preparation, and bounded readback for the shared MCP launcher."

from __future__ import annotations

import json
import os
from pathlib import Path
import re
from typing import Any, Callable, Mapping

from .mcp_paths import HEALTH_PATH

from .host_runtime_settings import (
    default_mounted_runtime,
    load_host_runtime_settings,
)
from runtime_settings_CS7.runtime_settings_CS7__public \
    import MOUNTED_SETTINGS_NAMES  # fmt: skip
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout


ROOT = Path(__file__).resolve().parents[6]

COMPOSE = Path(__file__).resolve().parent.parent / "shared-mcp.compose.yaml"
LEGACY_BIND = COMPOSE.with_name("shared-mcp-settings.compose.yaml")
LOCAL_IMAGE = "anechoic-runtime:local"
PORT_LABEL = "org.anechoic.shared-http-port"
DOCKER_ENV = (
    "HOME PATH DOCKER_HOST DOCKER_CONTEXT DOCKER_CONFIG "
    "XDG_RUNTIME_DIR TMPDIR HTTP_PROXY HTTPS_PROXY ALL_PROXY "
    "NO_PROXY http_proxy https_proxy all_proxy no_proxy"
).split()


class SharedLaunchError(ValueError):
    """A safe input or observed Docker boundary failure."""


def _image(value):
    if (
        not isinstance(value, str)
        or re.fullmatch(r"sha256:[0-9a-f]{64}\Z", value) is None
    ):
        raise SharedLaunchError("explicit_immutable_image_required")
    return value


def _path(value):
    path = Path(value)
    if path.is_symlink() or not path.is_file() or not path.is_absolute():
        raise SharedLaunchError("compose_file_unavailable")
    return path.resolve(strict=True)


def _docker_environment(context=None):
    docker = {
        name: os.environ[name] for name in DOCKER_ENV if name in os.environ
    }
    if context:
        docker.pop("DOCKER_HOST", None)
        docker["DOCKER_CONTEXT"] = context
    return docker


def _environment(config, image, mounted):
    native = mounted or config.source_path.name in MOUNTED_SETTINGS_NAMES
    return {
        **_docker_environment(config.docker_context),
        "ANECHOIC_IMAGE": image,
        "ANECHOIC_HOST_SETTINGS": "" if mounted else str(config.source_path),
        "ANECHOIC_MOUNTED_STARTUP": "1" if mounted else "0",
        "ANECHOIC_PROJECTS_ROOT": str(config.projects_root),
        "ANECHOIC_MCP_HTTP_PORT": str(config.http_port),
        "ANECHOIC_MAX_LOADED_PROJECTS": str(config.max_loaded_projects),
        "ANECHOIC_SHARED_RUNTIME_ID": config.shared_runtime_id,
        "ANECHOIC_LOG_LEVEL": config.log_level,
        "ANECHOIC_WORKBENCH_STORAGE": config.workbench_storage
        if native
        else os.environ.get(
            "ANECHOIC_WORKBENCH_STORAGE", config.workbench_storage
        ),
        "ANECHOIC_JOURNAL_STORAGE": config.journal_storage
        if native
        else os.environ.get(
            "ANECHOIC_JOURNAL_STORAGE", config.journal_storage
        ),
    }


def _prefix(compose, project):
    return "docker compose --env-file /dev/null --project-name".split() + [
        project,
        "-f",
        str(compose),
    ]


def _load_config(settings_path, mounted_folder):
    try:
        return load_host_runtime_settings(
            settings_path, base=ROOT, mounted_folder=mounted_folder
        )
    except (OSError, RuntimeError, ValueError, TypeError) as error:
        raise SharedLaunchError("invalid_host_settings") from error


def _inspect_image(docker, image, context):
    reference = LOCAL_IMAGE if image is None else image
    if (
        not isinstance(reference, str)
        or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/@-]*", reference) is None
    ):
        raise SharedLaunchError("selected_image_invalid")
    result = docker(
        ["docker", "image", "inspect", "--format", "{{json .}}", reference],
        _docker_environment(context),
        30,
    )
    if result is None or result.returncode != 0:
        raise SharedLaunchError("selected_image_unavailable")
    try:
        row = json.loads(result.stdout)
        identifier = _image(row["Id"])
        if reference.startswith("sha256:") and identifier != reference:
            raise ValueError("Image identity changed")
        return identifier, row["Config"]["Labels"] or {}
    except (KeyError, TypeError, ValueError) as error:
        raise SharedLaunchError("selected_image_invalid") from error


def prepare_config(
    settings_path=None,
    image=None,
    *,
    compose_file=None,
    timeout=None,
    mounted_folder=None,
    readiness_timeout=None,
    docker,
):
    mounted = mounted_folder is not None
    config = _load_config(settings_path, mounted_folder)
    if image is None:
        image = getattr(config, "image", None)
    if mounted and image is None:
        image = os.environ.get("ANECHOIC_SELECTED_IMAGE")
    needs_port = config is None or config.http_port is None
    pinned = isinstance(image, str) and re.fullmatch(
        r"sha256:[0-9a-f]{64}", image
    )
    if mounted and (needs_port or not pinned):
        image, labels = _inspect_image(
            docker, image, getattr(config, "docker_context", None)
        )
        if needs_port:
            try:
                defaults = default_mounted_runtime(
                    mounted_folder, int(labels[PORT_LABEL])
                )
            except (KeyError, TypeError, ValueError) as error:
                raise SharedLaunchError(
                    "selected_image_defaults_invalid"
                ) from error
            config = (
                defaults
                if config is None
                else config.model_copy(
                    update={"http_port": defaults.http_port}
                )
            )
    image = _image(image)
    compose = _path(compose_file or COMPOSE)
    project = "anechoic-shared-" + config.shared_runtime_id[:16]
    environment = _environment(config, image, mounted)
    prefix = _prefix(compose, project)
    if not mounted and compose_file is None:
        prefix += ["-f", str(_path(LEGACY_BIND))]
    return {
        "mode": "dry-run",
        "service": "shared-mcp",
        "image": image,
        "settings_path": str(config.source_path),
        "mounted_startup": mounted,
        "projects_root": str(config.projects_root),
        "http_port": config.http_port,
        "max_loaded_projects": config.max_loaded_projects,
        "shared_runtime_id": config.shared_runtime_id,
        "compose_file": str(compose),
        "command": prefix + ["up", "-d", "shared-mcp"],
        "environment": environment,
        "compose_prefix": prefix,
        "config": config,
    }


def _mounts_match(row, config, mounted):
    mounts = row.get("Mounts")
    if not isinstance(mounts, list):
        return False
    volumes = [
        m
        for m in mounts
        if isinstance(m, Mapping)
        and m.get("Type") == "volume"
        and m.get("Name") == "anechoic-framework-db"
        and m.get("Destination") == "/var/lib/anechoic"
        and m.get("RW") is True
    ]
    if len(volumes) != 1 or len(mounts) != (2 if mounted else 3):
        return False
    binds = []
    for mount in mounts:
        if not isinstance(mount, Mapping) or mount.get("Type") != "bind":
            continue
        rw = mount.get("RW")
        if not isinstance(rw, bool):
            mode = str(mount.get("Mode", "rw")).split(",", 1)[0]
            rw = mode != "ro" and not bool(mount.get("ReadOnly", False))
        binds.append((mount.get("Source"), mount.get("Destination"), rw))
    expected = {(str(config.projects_root), str(config.projects_root), True)}
    if not mounted:
        expected.add((str(config.source_path), str(config.source_path), False))
    return len(binds) == len(expected) and set(binds) == expected


def _ports_match(row, port):
    network = row.get("NetworkSettings")
    ports = network.get("Ports") if isinstance(network, Mapping) else None
    rows = ports.get("8092/tcp") if isinstance(ports, Mapping) else None
    if (
        isinstance(rows, list)
        and len(rows) == 1
        and isinstance(rows[0], Mapping)
    ):
        return rows[0].get("HostIp") == "127.0.0.1" and rows[0].get(
            "HostPort"
        ) == str(port)
    publishers = row.get("Publishers")
    if (
        isinstance(publishers, list)
        and len(publishers) == 1
        and isinstance(publishers[0], Mapping)
    ):
        value = publishers[0]
        return (
            value.get("Protocol") == "tcp"
            and value.get("TargetPort") == 8092
            and value.get("PublishedPort") == port
            and value.get("URL") == "127.0.0.1"
        )
    return False


def _runtime_match(row, prepared):
    state = row.get("State")
    return (
        row.get("Image") == prepared["image"]
        and isinstance(state, Mapping)
        and state.get("Status") == "running"
        and _mounts_match(row, prepared["config"], prepared["mounted_startup"])
        and _ports_match(row, prepared["config"].http_port)
    )


def inspect_runtime(docker: Callable[..., Any], prepared):
    prefix = prepared["compose_prefix"]
    listed = docker(
        prefix + ["ps", "--all", "-q", "shared-mcp"],
        prepared["environment"],
        30,
    )
    identifiers = str(getattr(listed, "stdout", "") or "").split()
    if (
        listed is None
        or getattr(listed, "returncode", 1) != 0
        or len(identifiers) != 1
    ):
        return False
    inspected = docker(
        [
            "docker",
            "container",
            "inspect",
            "--format",
            "{{json .}}",
            identifiers[0],
        ],
        prepared["environment"],
        30,
    )
    if inspected is None or getattr(inspected, "returncode", 1) != 0:
        return False
    try:
        row = json.loads(getattr(inspected, "stdout", ""))
        if isinstance(row, list):
            row = row[0] if len(row) == 1 else None
        if not isinstance(row, Mapping):
            row = None
    except TypeError, ValueError, json.JSONDecodeError:
        row = None
    return bool(row and _runtime_match(row, prepared))


def health_ready(opener, port):
    try:
        response = opener(
            f"http://127.0.0.1:{port}{HEALTH_PATH}",
            timeout=runtime_timeout("probe"),
        )
        try:
            return json.load(response).get("state")
        finally:
            close = getattr(response, "close", None)
            if close:
                close()
    except Exception:
        return None
