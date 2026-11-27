"""Validated Header columns and their projected values."""

from collections.abc import Mapping
import datetime as dt
import json
from pathlib import Path
from typing import Any
from pydantic import ConfigDict
from pydantic.dataclasses import dataclass
from .declared_header_rules import HeaderRule
from .header_column_rules import _rule_applies, _rule_shape, _rule_asset
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import (
        header_value,
        canonical,
        json_value,
    )  # fmt: skip


@dataclass(config=ConfigDict(strict=True, extra="forbid"), frozen=True)
class HeaderColumn:
    """One source-faithful Header value."""

    path: tuple[str, ...]
    name: str
    format: str
    populated: bool
    reader: str | None = None
    rules: tuple[HeaderRule, ...] = ()

    def applies(self, row: Mapping[str, Any]) -> bool:
        return not self.rules or any(
            _rule_applies(rule, row) for rule in self.rules
        )


@dataclass(config=ConfigDict(strict=True, extra="forbid"), frozen=True)
class HeaderSchema:
    """The derived, reproducible Header part of the public atoms schema."""

    columns: tuple[HeaderColumn, ...]

    @property
    def shape(self) -> tuple[tuple[object, ...], ...]:
        """Table shape without declaration provenance."""
        return tuple(
            (
                column.path,
                column.name,
                column.format,
                column.populated,
                column.reader,
                tuple(sorted({_rule_shape(rule) for rule in column.rules})),
            )
            for column in self.columns
        )

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(column.name for column in self.columns)

    @property
    def json_names(self) -> frozenset[str]:
        return frozenset(
            column.name for column in self.columns if column.format == "JSON"
        )

    @property
    def status_names(self) -> tuple[str, ...]:
        return tuple(
            column.name
            for column in self.columns
            if column.path[-1:] == ("status",) and column.format == "VARCHAR"
        )

    def value(self, row: Mapping[str, Any], column: HeaderColumn) -> Any:
        if not column.applies(row):
            return None
        header = row.get("header_json")
        if column.reader is not None:
            if not isinstance(header, dict):
                return None
            present, resolved = header_value(header, column.reader)
            if not present:
                return None
            if column.format == "TIMESTAMPTZ":
                timestamp = (
                    dt.datetime.fromisoformat(resolved.replace("Z", "+00:00"))
                    if isinstance(resolved, str)
                    else resolved
                )
                if isinstance(timestamp, dt.datetime) and (
                    timestamp.tzinfo is None or timestamp.utcoffset() is None
                ):
                    raise ValueError(
                        f"Header {column.reader} requires an offset-bearing "
                        "timestamp"
                    )
                return timestamp
            return resolved
        value: Any = header
        for key in column.path:
            if not isinstance(value, Mapping) or key not in value:
                return None
            value = value[key]
        return value

    def validate(self, row: Mapping[str, Any]) -> None:
        """Reject a value that cannot occupy its declared SQL type."""
        for column in self.columns:
            value = self.value(row, column)
            if value is not None and not _matches_format(value, column.format):
                raise ValueError(
                    f"Header {column.name} requires {column.format}"
                )

    def asset(self) -> dict[str, object]:
        return {
            "version": 1,
            "header_columns": [
                {
                    "path": list(column.path),
                    "name": column.name,
                    "format": column.format,
                    "populated": column.populated,
                    "reader": column.reader,
                    **(
                        {"rules": [_rule_asset(rule) for rule in column.rules]}
                        if column.rules
                        else {}
                    ),
                }
                for column in self.columns
            ],
        }

    def write(self, path: Path | None) -> None:
        if path is not None:
            path.write_text(
                json.dumps(self.asset(), ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )


def _matches_format(value: object, format_name: str) -> bool:
    if format_name == "VARCHAR":
        return isinstance(value, str)
    if format_name == "BIGINT":
        return type(value) is int and -(2**63) <= value < 2**63
    if format_name == "BOOLEAN":
        return type(value) is bool
    if format_name == "TIMESTAMPTZ":
        return (
            isinstance(value, dt.datetime)
            and value.tzinfo is not None
            and value.utcoffset() is not None
        )
    if format_name != "JSON":
        return False
    try:
        canonical(json_value(value))
    except TypeError, ValueError:
        return False
    return True
