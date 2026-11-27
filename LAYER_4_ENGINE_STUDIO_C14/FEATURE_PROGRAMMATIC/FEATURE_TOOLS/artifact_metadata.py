"""Shared metadata reads and atomic artifact writes."""

from __future__ import annotations


import datetime as dt
import os
import tomllib
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import atomic_tempfile  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.project_runtime import (
    repository_root as temporary_project_root,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import bound_selection  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import read_settings_carrier  # fmt: skip
from collections.abc import Mapping


SETTINGS_PATH = Path(".anechoic_anechoic/anechoic_project_settings.toml")
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S %z"


def _identity_settings(root: Path):
    selection = bound_selection(root)
    path = (
        selection.settings_path
        if selection is not None
        else root / SETTINGS_PATH
    )
    if not path.is_file() or path.is_symlink():
        raise ValueError(
            f"Project Settings Carrier is missing or invalid: {SETTINGS_PATH}"
        )
    try:
        return (
            selection.settings
            if selection is not None
            else read_settings_carrier(path)
        )
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise ValueError(
            f"invalid Project Settings: {SETTINGS_PATH}"
        ) from error


def project_identity(root: Path) -> dict[str, dict[str, object]]:
    """Read identity from the selected Project Settings Carrier."""
    settings = _identity_settings(root)
    project = settings.get("project")
    artifacts = settings.get("artifacts")
    identity = (
        artifacts.get("identity") if isinstance(artifacts, Mapping) else None
    )
    if not isinstance(project, Mapping) or not isinstance(identity, Mapping):
        raise ValueError(
            "Project Settings lacks project or artifacts.identity"
        )
    for key in ("key", "name", "repository_slug"):
        value = project.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Project Settings lacks project.{key}")
    if project["name"] != project["name"].strip().lower():
        raise ValueError(
            "Project Settings project.name must be lowercase without "
            "surrounding whitespace"
        )
    prefix = identity.get("project_prefix")
    if not isinstance(prefix, str) or not prefix.strip():
        raise ValueError(
            "Project Settings lacks artifacts.identity.project_prefix"
        )
    obsolete = project.get("obsolete_names", [])
    if not isinstance(obsolete, (list, tuple)) or any(
        not isinstance(name, str) or not name for name in obsolete
    ):
        raise ValueError(
            "Project Settings project.obsolete_names must be a list of names"
        )
    return {
        "project": dict(project, obsolete_names=list(obsolete)),
        "identity": dict(identity),
    }


def repository_root(path: Path) -> Path:
    selection = bound_selection()
    if selection is not None:
        if not path.resolve().is_relative_to(selection.root):
            raise RuntimeError("carrier is outside the selected Project")
        return selection.root
    for candidate in (path.resolve(), *path.resolve().parents):
        if (candidate / SETTINGS_PATH).is_file():
            return candidate
    raise RuntimeError(f"cannot locate {SETTINGS_PATH} from {path}")


def configured_timezone(root: Path) -> dt.tzinfo | None:
    selection = bound_selection(root)
    settings = (
        selection.settings
        if selection is not None
        else read_settings_carrier(root / SETTINGS_PATH)
    )
    value = settings.get("artifact_timestamps", {}).get("timezone", "local")
    return _timezone_value(value)


def _timezone_value(value: str) -> dt.tzinfo | None:
    if value == "local":
        return None
    if value == "UTC":
        return dt.UTC
    try:
        return ZoneInfo(value)
    except ZoneInfoNotFoundError as error:
        raise RuntimeError(
            f"unknown artifact timestamp timezone: {value}"
        ) from error


def _timestamp(timezone: dt.tzinfo | None) -> str:
    moment = (
        dt.datetime.now().astimezone()
        if timezone is None
        else dt.datetime.now(timezone)
    )
    return moment.strftime(TIMESTAMP_FORMAT)


def current_timestamp(root: Path) -> str:
    return _timestamp(configured_timezone(root))


def atomic_write(path: Path, text: str, *, mode: int | None = None) -> None:
    descriptor, temporary_name = atomic_tempfile(
        temporary_project_root(path), path, "artifact_metadata"
    )
    try:
        with os.fdopen(
            descriptor, "w", encoding="utf-8", newline="\n"
        ) as handle:
            handle.write(text)
            handle.flush()
            if mode is not None:
                os.fchmod(handle.fileno(), mode)
            os.fsync(handle.fileno())
        os.replace(temporary_name, path)
    except BaseException:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise
