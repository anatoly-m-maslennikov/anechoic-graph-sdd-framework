"""Source records and path rules shared by the Graph and its consumers."""

from pathlib import PurePosixPath
from typing import Annotated, Literal

from pydantic import (
    ConfigDict,
    Field,
    StrictStr,
    TypeAdapter,
    ValidatorFunctionWrapHandler,
    field_validator,
)
from pydantic.dataclasses import dataclass

from .source_language import (
    NATIVE_DEPENDENCY_LANGUAGES as NATIVE_DEPENDENCY_LANGUAGES,
    _file_language as _file_language,
    _suffix_language as _suffix_language,
)


_STRICT = ConfigDict(strict=True, extra="forbid")


@dataclass(frozen=True, slots=True, config=_STRICT)
class ImportSite:
    module: str
    name: str | None
    level: int
    line: int
    column: int
    type_only: bool = False
    previous_image: bool = False


@dataclass(frozen=True, slots=True, config=_STRICT)
class Source:
    language: str
    status: str
    signature: str
    imports: tuple[ImportSite, ...] = ()
    error_message: str | None = None
    forwarded: tuple[tuple[str, str, int, int], ...] = ()
    named_uses: tuple[tuple[str, int, int], ...] = ()

    @field_validator("imports", "forwarded", "named_uses", mode="wrap")
    @classmethod
    def _retain_sites(cls, value, validate: ValidatorFunctionWrapHandler):
        validated = validate(value)
        return (
            value
            if isinstance(value, tuple) and value == validated
            else validated
        )


SOURCE_RECORDS = TypeAdapter(dict[str, Source])

type CallSiteRow = tuple[
    StrictStr,
    StrictStr,
    StrictStr | None,
    StrictStr,
    Annotated[int, Field(strict=True, ge=1)],
    Annotated[int, Field(strict=True, ge=0)],
    StrictStr,
    Literal["in_process", "cli", "http", "ipc"],
    Literal["resolved", "unresolved"],
    StrictStr | None,
    StrictStr | None,
    StrictStr | None,
    StrictStr | None,
    StrictStr | None,
]
CALL_SITES = TypeAdapter(list[CallSiteRow])


REALIZATION_PROJECTION_MODULE = (
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
    "FEATURE_IMPORT_GRAPH_C61.stg_projection__pub"
)
SUFFIX = ".spec_trace.md"
PACKAGE_SUFFIX = "__spec_bind.yaml"


def request_realization(client, operation, **fields):
    response = client.request({"operation": operation, **fields})
    if "error" in response:
        raise RuntimeError(response["error"])
    return response["result"]


def is_trace_path(relative):
    return isinstance(relative, str) and relative.endswith(
        (PACKAGE_SUFFIX, SUFFIX)
    )


def is_measurement_input(relative):
    path = PurePosixPath(relative)
    return path.name.endswith(("__spec_bind.yaml", ".spec_trace.md")) or (
        "assets" in path.parts
        and any(part.endswith("__tests") for part in path.parts[:-1])
    )


def text_line_count(data):
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return 0
    if b"\0" in data:
        return 0
    return len(data.splitlines())


_EXCLUDED_PARTS = frozenset(
    {
        ".anechoic_archive",
        ".anechoic_install",
        ".anechoic_legacy",
        ".anechoic_runtime",
        ".anechoic_tmp",
        ".anechoic_anechoic",
        ".cache",
        ".git",
        ".hg",
        ".mypy_cache",
        ".nox",
        ".pytest_cache",
        ".ruff_cache",
        ".runtime",
        ".svn",
        ".tox",
        ".venv",
        "__pycache__",
        "archive",
        "archives",
        "build",
        "coverage",
        "dist",
        "dist-packages",
        "env",
        "generated",
        "gen",
        "history",
        "node_modules",
        "out",
        "migration-evidence",
        "site-packages",
        "target",
        "temp",
        "tmp",
        "vendor",
        "venv",
    }
)


def excluded_source_path(relative: str, *, directory: bool = False) -> bool:
    parts = PurePosixPath(relative).parts
    folder_parts = parts if directory else parts[:-1]
    return any(
        part.startswith((".", "_anechoic_")) for part in folder_parts
    ) or any(part.casefold() in _EXCLUDED_PARTS for part in parts)
