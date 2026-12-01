"""Load mounted Studio settings and resolve runtime deadlines."""

from functools import lru_cache
import os
from pathlib import Path
import stat
from time import monotonic

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__pub import (
    CEILINGS,
    ReadContext,
    open_regular,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.settings_carrier__pub import (
    read_settings_carrier,
)

from ._timeout_settings import (
    DEFAULT_TIMEOUTS,
    ContainerStartupSettings as ContainerStartupSettings,
    TimeoutSettings,
    parse_container_settings as parse_container_settings,
)

CONTAINER_SETTINGS_FILENAME = ".anechoic_global_runtime_settings.toml"
MOUNTED_SETTINGS_NAMES = (
    CONTAINER_SETTINGS_FILENAME,
    ".anechoic_runtime_config.toml",
)


def mounted_settings_path(root: Path) -> Path:
    preferred, previous = (root / name for name in MOUNTED_SETTINGS_NAMES)
    if preferred.exists() or preferred.is_symlink():
        return preferred
    if previous.exists() or previous.is_symlink():
        return previous
    return preferred


def read_container_settings(
    mounted_folder: str | Path,
    *,
    filename: str | None = None,
    use_image_defaults: bool = False,
) -> ContainerStartupSettings | None:
    root = Path(os.path.abspath(mounted_folder))
    if filename is None:
        filename = mounted_settings_path(root).name
    if filename not in MOUNTED_SETTINGS_NAMES:
        raise ValueError("Invalid mounted runtime settings filename")
    root_fd = open_regular(root, directory=True)
    try:
        path = root / filename
        try:
            fd = os.open(
                path.name,
                os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                dir_fd=root_fd,
            )
        except FileNotFoundError:
            return None
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode) or info.st_mode & 0o022:
                raise ValueError(
                    "container settings must be writable only by its owner"
                )
        finally:
            os.close(fd)
        limits = {**CEILINGS, "max_file_bytes": 4096}
        limits.pop("timeout_seconds")
        reader = ReadContext(roots=[str(root)], limits=limits)
        document = read_settings_carrier(path, read_bytes=reader.read)
        if (
            reader.versions[str(path)] != reader.version(info)
            or reader.currentness()["state"] != "unchanged"
        ):
            raise ValueError("container settings changed during read")
        return parse_container_settings(
            document, use_image_defaults=use_image_defaults
        )
    finally:
        os.close(root_fd)


@lru_cache(maxsize=1)
def _mounted_settings(source: str | None) -> ContainerStartupSettings | None:
    if source is None:
        return None
    path = Path(source)
    if path.name not in MOUNTED_SETTINGS_NAMES:
        return None
    settings = read_container_settings(
        path.parent,
        filename=path.name,
        use_image_defaults=os.environ.get("ANECHOIC_MOUNTED_STARTUP") == "1",
    )
    if settings is None:
        raise FileNotFoundError(f"Runtime settings file is missing: {path}")
    return settings


@lru_cache(maxsize=1)
def _settings_source(
    source, namespace, project_root, mounted_root
) -> str | None:
    if mounted_root is not None:
        candidate = Path(mounted_root) / CONTAINER_SETTINGS_FILENAME
        return (
            str(candidate)
            if candidate.exists() or candidate.is_symlink()
            else None
        )
    if source:
        return source
    root = "/project" if namespace == "docker" else project_root
    if root is None:
        return None
    candidate = mounted_settings_path(Path(root))
    return (
        str(candidate)
        if candidate.exists() or candidate.is_symlink()
        else None
    )


def runtime_timeout(
    name: str,
    *,
    settings: ContainerStartupSettings | None = None,
    mounted_folder: Path | None = None,
) -> float | None:
    if (
        mounted_folder is not None
        and os.environ.get("ANECHOIC_MOUNTED_STARTUP") != "1"
    ):
        settings = read_container_settings(
            mounted_folder, use_image_defaults=True
        )
    if settings is None:
        settings = _runtime_settings()
    timeouts = settings.timeouts if settings is not None else DEFAULT_TIMEOUTS
    duration = timeouts.duration(name)
    if os.environ.get("ANECHOIC_TEST_IMAGE_DEADLINES") == "0":
        return None
    return duration


def _runtime_settings():
    mounted_root = None
    if os.environ.get("ANECHOIC_MOUNTED_STARTUP") == "1":
        mounted_root = os.environ.get("ANECHOIC_PROJECTS_ROOT")
        if not mounted_root:
            raise ValueError("Mounted runtime settings root is unavailable")
    return _mounted_settings(
        _settings_source(
            os.environ.get("ANECHOIC_HOST_SETTINGS"),
            os.environ.get("ANECHOIC_RUNTIME_NAMESPACE"),
            os.environ.get("ANECHOIC_PROJECT_ROOT"),
            mounted_root,
        )
    )


def atom_lifecycle_read_mode(*, settings=None):
    if settings is None:
        settings = _runtime_settings()
    return settings.atom_lifecycle.read_mode if settings else "filesystem"


def atom_lifecycle_routing():
    settings = _runtime_settings()
    return settings.atom_lifecycle.routing if settings else "direct"


def runtime_deadline(name: str) -> float | None:
    duration = runtime_timeout(name)
    return None if duration is None else monotonic() + duration


def runtime_timeout_values(settings: ContainerStartupSettings | None) -> dict:
    return {
        name.removesuffix("_seconds"): runtime_timeout(
            name.removesuffix("_seconds"), settings=settings
        )
        for name in TimeoutSettings.model_fields
        if name.endswith("_seconds")
    }


def remaining_timeout(deadline: float | None) -> float | None:
    return None if deadline is None else max(0.0, deadline - monotonic())
