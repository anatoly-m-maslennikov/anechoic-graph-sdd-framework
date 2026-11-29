"""Source records and path rules shared by the Graph and its consumers."""

from pathlib import PurePosixPath

from pydantic import (
    ConfigDict,
    TypeAdapter,
    ValidatorFunctionWrapHandler,
    field_validator,
)
from pydantic.dataclasses import dataclass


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
