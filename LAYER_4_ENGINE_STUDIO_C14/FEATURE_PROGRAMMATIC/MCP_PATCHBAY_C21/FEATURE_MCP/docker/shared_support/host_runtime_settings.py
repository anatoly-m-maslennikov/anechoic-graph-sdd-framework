"""Read the machine-local settings for the shared MCP launcher."""

from hashlib import sha256
import os
from pathlib import Path
import stat
from typing import Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from runtime_settings_CS7.runtime_settings_CS7__public import (
    CONTAINER_SETTINGS_FILENAME,
    MOUNTED_SETTINGS_NAMES,
    read_container_settings,
    mounted_settings_path,
    parse_container_settings,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.settings_carrier__pub import (
    read_settings_carrier,
)

from .runtime_log_level import LOG_LEVELS


_MAX_BYTES = 4 * 1024


class _Settings(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)


class _SharedMcp(_Settings):
    project_root: str | None = None
    projects_root: str | None = None
    http_port: int = Field(ge=1, le=65535)
    max_loaded_projects: int = Field(default=2, ge=1, le=64)

    @model_validator(mode="after")
    def check_root(self) -> Self:
        if (self.project_root is None) == (self.projects_root is None):
            raise ValueError("Exactly one shared host root is required")
        return self


class _ProjectDefaults(_Settings):
    workbench_storage: Literal["disk", "memory"] = "disk"
    journal_storage: Literal["files", "duckdb"] = "files"


class _Logging(_Settings):
    level: str = "INFO"

    @field_validator("level")
    @classmethod
    def check_level(cls, value: str) -> str:
        if value not in LOG_LEVELS:
            raise ValueError("Invalid shared host logging level")
        return value


class _Document(_Settings):
    schema_version: int = Field(ge=1, le=1)
    shared_mcp: _SharedMcp
    project_defaults: _ProjectDefaults = Field(
        default_factory=_ProjectDefaults
    )
    logging: _Logging = Field(default_factory=_Logging)


class HostRuntimeSettings(_Settings):
    source_path: Path
    projects_root: Path
    http_port: int | None
    max_loaded_projects: int
    single_project: bool
    workbench_storage: str
    journal_storage: str
    log_level: str
    image: str | None = None
    docker_context: str | None = None

    @property
    def shared_runtime_id(self) -> str:
        return sha256(
            f"{self.source_path}\0{self.projects_root}".encode("utf-8")
        ).hexdigest()


def _canonical_path(value: Path | str, base: Path | None = None) -> Path:
    if (
        not isinstance(value, (Path, str))
        or not str(value)
        or "\0" in str(value)
    ):
        raise ValueError("Invalid shared host path")
    path = Path(value).expanduser()
    if ".." in path.parts or (base is None and not path.is_absolute()):
        raise ValueError("Unsafe shared host path")
    if base is not None:
        path = base / path
    if path.resolve(strict=True) != path:
        raise ValueError("Shared host path must be canonical")
    return path


def _version(info: os.stat_result) -> tuple[int, ...]:
    return (
        info.st_dev,
        info.st_ino,
        info.st_mode,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )


def _read(source: Path) -> bytes:
    before = source.lstat()
    if (
        not stat.S_ISREG(before.st_mode)
        or before.st_mode & 0o022
        or before.st_size > _MAX_BYTES
    ):
        raise ValueError("Unsafe shared host settings file")
    with os.fdopen(
        os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb"
    ) as stream:
        version = _version(before)
        if _version(os.fstat(stream.fileno())) != version:
            raise ValueError("Shared host settings changed before read")
        raw = stream.read(_MAX_BYTES + 1)
        if (
            len(raw) != before.st_size
            or source.resolve(strict=True) != source
            or _version(os.fstat(stream.fileno())) != version
            or _version(source.lstat()) != version
        ):
            raise ValueError("Shared host settings changed during read")
    return raw


def _folder_settings(mounted_folder):
    root = _canonical_path(mounted_folder)
    if root.parent == root or not root.is_dir():
        raise ValueError("Shared host root must be a canonical directory")
    settings = read_container_settings(
        root, filename=CONTAINER_SETTINGS_FILENAME, use_image_defaults=True
    )
    if settings is None:
        return None
    if settings.mode != "projects":
        raise ValueError(
            "Folder-only startup requires container.mode = projects"
        )
    return _container_config(
        root / CONTAINER_SETTINGS_FILENAME, root, settings
    )


def load_host_runtime_settings(
    path: Path | str | None,
    *,
    base: Path,
    mounted_folder: Path | str | None = None,
) -> HostRuntimeSettings | None:
    if path is not None and mounted_folder is not None:
        raise ValueError("Only one settings locator is allowed")
    if mounted_folder is not None:
        return _folder_settings(mounted_folder)
    if path is None:
        config_home = Path(
            os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
        )
        path = config_home / "anechoic/runtime.toml"
    source = _canonical_path(path, base)
    document_data = read_settings_carrier(source, read_bytes=_read)
    if source.name in MOUNTED_SETTINGS_NAMES:
        return _native_settings(source, document_data)
    document = _Document.model_validate(document_data)
    shared = document.shared_mcp
    single = shared.project_root is not None
    root = _canonical_path(
        shared.project_root if single else shared.projects_root
    )
    if root.parent == root or not root.is_dir():
        raise ValueError("Shared host root must be a canonical directory")
    native_source = mounted_settings_path(root)
    try:
        native_data = read_settings_carrier(native_source, read_bytes=_read)
    except FileNotFoundError:
        pass
    else:
        return _native_settings(native_source, native_data)
    return HostRuntimeSettings(
        source_path=source,
        projects_root=root,
        http_port=shared.http_port,
        max_loaded_projects=shared.max_loaded_projects,
        single_project=single,
        workbench_storage=document.project_defaults.workbench_storage,
        journal_storage=document.project_defaults.journal_storage,
        log_level=document.logging.level,
    )


def _native_settings(source: Path, document: dict) -> HostRuntimeSettings:
    settings = parse_container_settings(document)
    root = _canonical_path(source.parent)
    if root.parent == root or not root.is_dir():
        raise ValueError("Shared host root must be a canonical directory")
    return _container_config(source, root, settings)


def default_mounted_runtime(root, http_port):
    root = _canonical_path(root)
    return _container_config(
        root / CONTAINER_SETTINGS_FILENAME,
        root,
        parse_container_settings(None, default_http_port=http_port),
    )


def _container_config(source, root, settings):
    return HostRuntimeSettings(
        source_path=source,
        projects_root=root,
        http_port=settings.http_port,
        max_loaded_projects=settings.max_loaded_projects,
        single_project=settings.mode == "project",
        workbench_storage=settings.workbench_storage,
        journal_storage=settings.journal_storage,
        log_level=settings.log_level,
        image=settings.image,
        docker_context=settings.docker_context,
    )
