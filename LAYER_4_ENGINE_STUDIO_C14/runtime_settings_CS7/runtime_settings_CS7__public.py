"""Legacy CS7 API backed by Studio's shared runtime settings."""

from ENGINE_STUDIO_C200.LIBRARIES._runtime_settings import (
    CONTAINER_SETTINGS_FILENAME,
    MOUNTED_SETTINGS_NAMES,
    _runtime_settings,
    mounted_settings_path,
    read_container_settings,
    remaining_timeout,
    runtime_deadline,
    runtime_timeout,
    runtime_timeout_values,
)

from ._timeout_settings import (
    DEFAULT_TIMEOUTS,
    ContainerStartupSettings,
    TimeoutSettings,
    parse_container_settings,
)

__all__ = (
    "CONTAINER_SETTINGS_FILENAME",
    "DEFAULT_TIMEOUTS",
    "MOUNTED_SETTINGS_NAMES",
    "ContainerStartupSettings",
    "TimeoutSettings",
    "atom_lifecycle_read_mode",
    "atom_lifecycle_routing",
    "mounted_settings_path",
    "parse_container_settings",
    "read_container_settings",
    "remaining_timeout",
    "runtime_deadline",
    "runtime_timeout",
    "runtime_timeout_values",
)


def atom_lifecycle_read_mode(*, settings=None):
    if settings is None:
        settings = _runtime_settings()
    return settings.atom_lifecycle.read_mode if settings else "filesystem"


def atom_lifecycle_routing():
    settings = _runtime_settings()
    return settings.atom_lifecycle.routing if settings else "direct"
