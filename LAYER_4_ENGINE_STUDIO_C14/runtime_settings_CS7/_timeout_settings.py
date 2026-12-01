"""Validate the shared runtime timeout configuration."""

from dataclasses import fields
import re
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.dataclasses import dataclass


_Seconds = Annotated[float, Field(gt=0, allow_inf_nan=False)]


class TimeoutSettings(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    enabled: bool = True
    build_seconds: _Seconds = 600
    work_seconds: _Seconds = 120
    io_seconds: _Seconds = 300
    lifecycle_seconds: _Seconds = 300
    lifecycle_wait_seconds: _Seconds = 610
    analysis_seconds: _Seconds = 60
    request_seconds: _Seconds = 30
    drain_seconds: _Seconds = 15
    shutdown_seconds: _Seconds = 5
    probe_seconds: _Seconds = 0.5

    def duration(self, name: str) -> float | None:
        field = f"{name}_seconds"
        if field not in type(self).model_fields:
            raise ValueError(f"Unknown runtime timeout: {name}")
        return getattr(self, field) if self.enabled else None


DEFAULT_TIMEOUTS = TimeoutSettings()


class AtomLifecycleSettings(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    read_mode: Literal["filesystem", "database"] = "filesystem"
    routing: Literal["direct", "legacy"] = "direct"


class RetentionSettings(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    temporary_hours: Annotated[int, Field(gt=0)] = 48
    release_logs_days: Annotated[int, Field(gt=0)] = 30


@dataclass(
    frozen=True,
    config=ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True),
)
class ContainerStartupSettings:
    http_port: int | None
    mode: str = "project"
    image: str | None = None
    docker_context: str | None = None
    build_if_missing: bool = True
    build_timeout_seconds: int = 600
    startup_timeout_seconds: int = 420
    readiness_timeout_seconds: int = 420
    max_loaded_projects: int = 2
    workbench_storage: str = "disk"
    journal_storage: str = "files"
    log_level: str = "INFO"
    timeouts: TimeoutSettings = DEFAULT_TIMEOUTS
    atom_lifecycle: AtomLifecycleSettings = AtomLifecycleSettings()
    retention: RetentionSettings = RetentionSettings()


def parse_container_settings(
    document: dict[str, Any] | None,
    *,
    default_http_port: int | None = None,
    use_image_defaults: bool = False,
) -> ContainerStartupSettings:
    use_image_defaults |= default_http_port is not None
    if document is None and use_image_defaults:
        document = {}
    fields = _container_fields(
        document,
        use_image_defaults=use_image_defaults,
        default_http_port=default_http_port,
    )
    timeouts = document.get("timeouts", {})
    if isinstance(timeouts, dict) and "build_timeout_seconds" in fields:
        timeouts = {
            "build_seconds": fields["build_timeout_seconds"],
            **timeouts,
        }
    timeouts = TimeoutSettings.model_validate(timeouts)
    lifecycle = AtomLifecycleSettings.model_validate(
        document.get("atom_lifecycle", {})
    )
    retention = RetentionSettings.model_validate(document.get("retention", {}))
    settings = ContainerStartupSettings(
        **fields,
        timeouts=timeouts,
        atom_lifecycle=lifecycle,
        retention=retention,
    )
    for name, maximum in (
        ("http_port", 65535),
        ("build_timeout_seconds", 600),
        ("startup_timeout_seconds", 420),
        ("readiness_timeout_seconds", 900),
        ("max_loaded_projects", 64),
    ):
        value = getattr(settings, name)
        if name == "http_port" and value is None and use_image_defaults:
            continue
        if type(value) is not int or not 1 <= value <= maximum:
            raise ValueError(f"invalid container.{name}")
    for name, options in (
        ("mode", ("project", "projects")),
        ("workbench_storage", ("disk", "memory")),
        ("journal_storage", ("files", "duckdb")),
        ("log_level", ("INFO", "DEBUG", "WARNING", "ERROR")),
    ):
        if getattr(settings, name) not in options:
            raise ValueError(f"invalid container.{name}")
    image_pattern = (
        r"[A-Za-z0-9][A-Za-z0-9._:/@-]*"
        if use_image_defaults
        else r"sha256:[0-9a-f]{64}"
    )
    if settings.image is not None and not re.fullmatch(
        image_pattern, settings.image
    ):
        raise ValueError("invalid container.image")
    if settings.docker_context is not None and not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9_.-]*", settings.docker_context
    ):
        raise ValueError("invalid container.docker_context")
    return settings


def _container_fields(document, *, use_image_defaults, default_http_port):
    if not isinstance(document, dict) or set(document) - {
        "schema_version",
        "container",
        "timeouts",
        "atom_lifecycle",
        "retention",
    }:
        raise ValueError("invalid container settings document")
    version = document.get("schema_version", 1)
    if type(version) is not int or version != 1:
        raise ValueError("invalid container settings schema_version")
    values = document.get("container", {} if use_image_defaults else None)
    names = {field.name for field in fields(ContainerStartupSettings)} - {
        "timeouts",
        "atom_lifecycle",
        "retention",
    }
    if not isinstance(values, dict) or set(values) - names - {"control_root"}:
        raise ValueError("invalid container settings fields")
    if not use_image_defaults and "http_port" not in values:
        raise ValueError("container.http_port is required")
    admitted = {key: value for key, value in values.items() if key in names}
    if use_image_defaults:
        admitted.setdefault("http_port", default_http_port)
        admitted.setdefault("mode", "projects")
    return admitted
