"""Build the Workbench Header SQL schema from raw source Headers."""

from __future__ import annotations

from pydantic import ConfigDict, WrapValidator
from pydantic.dataclasses import dataclass

from collections.abc import Mapping, Sequence
from dataclasses import field
from pathlib import Path
import re
from typing import Annotated, Any

from .header_schema import (
    HeaderColumn as HeaderColumn,
    HeaderSchema as HeaderSchema,
)
from .header_schema import _matches_format as _matches_format
from .header_contributions import (
    _Contribution,
    _collect_contribution,
    _add,
    _remove,
)
from .declared_header_rules import HeaderRule, compile_header_rules
from .header_column_rules import (
    _reader_name,
    _rule_key,
    _selector_metadata,
)


from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import header_field_paths  # fmt: skip

_NAME = re.compile(r"[^a-z0-9_]")
_SEPARATORS = re.compile(r"[\s-]+")


def _retain_mapping(value, handler):
    handler(value)
    return value


@dataclass(config=ConfigDict(strict=True, extra="forbid"), frozen=True)
class HeaderSchemaState:
    """Header aggregates updated from exact materialized deltas."""

    direct_counts: Annotated[
        Mapping[tuple[str, ...], int], WrapValidator(_retain_mapping)
    ] = field(default_factory=dict)
    format_counts: Annotated[
        Mapping[tuple[str, ...], Mapping[str, int]],
        WrapValidator(_retain_mapping),
    ] = field(default_factory=dict)
    populated_counts: Annotated[
        Mapping[tuple[str, ...], int], WrapValidator(_retain_mapping)
    ] = field(default_factory=dict)

    @classmethod
    def from_atoms(
        cls, atom_rows: Sequence[Mapping[str, Any]]
    ) -> HeaderSchemaState:
        new_rows = {}
        for index, row in enumerate(atom_rows):
            key = _source_key(row, index)
            new_rows[key if key not in new_rows else f"<row:{index}>"] = row
        return cls().updated({}, new_rows)

    @property
    def schema(self) -> HeaderSchema:
        names: dict[str, tuple[str, ...]] = {}
        columns = []
        for path in sorted(self.direct_counts, key=_column_name):
            name = _column_name(path)
            previous = names.setdefault(name, path)
            if previous != path:
                raise ValueError(
                    f"Header SQL column collision: {'.'.join(previous)} and "
                    f"{'.'.join(path)} -> {name}"
                )
            formats = self.format_counts.get(path, {})
            columns.append(
                HeaderColumn(
                    path,
                    name,
                    next(iter(formats)) if len(formats) == 1 else "JSON",
                    self.populated_counts.get(path, 0) > 0,
                )
            )
        return HeaderSchema(tuple(columns))

    def updated(
        self,
        old_rows: Mapping[str, Mapping[str, Any]],
        new_rows: Mapping[str, Mapping[str, Any]],
    ) -> HeaderSchemaState:
        """Return a state after removing old and adding new source rows."""
        direct_counts = dict(self.direct_counts)
        format_counts = {
            path: dict(counts) for path, counts in self.format_counts.items()
        }
        populated_counts = dict(self.populated_counts)
        for rows, update in ((old_rows, _remove), (new_rows, _add)):
            for source_path, row in rows.items():
                if not isinstance(source_path, str) or not source_path:
                    raise ValueError(
                        "Header source path must be a non-empty string"
                    )
                if (contribution := _contribution(row)) is not None:
                    update(
                        contribution,
                        direct_counts,
                        format_counts,
                        populated_counts,
                    )
        return HeaderSchemaState(
            direct_counts, format_counts, populated_counts
        )


def schema_asset_path(database_path: Path | None) -> Path | None:
    return (
        database_path.parent / "projection-schema.json"
        if database_path is not None
        else None
    )


def infer_header_schema(
    atom_rows: Sequence[Mapping[str, Any]],
) -> HeaderSchema:
    """Return observed Header columns; relations stay graph materialized."""
    return HeaderSchemaState.from_atoms(atom_rows).schema


def declared_header_schema(rules: Sequence[HeaderRule]) -> HeaderSchema:
    """Bind literal Header declarations to the shared carrier adapter."""
    grouped: dict[tuple[tuple[str, ...], str, str, str], list[HeaderRule]] = {}
    names: dict[str, tuple[tuple[str, ...], str, str]] = {}
    for rule in sorted(rules, key=_rule_key):
        if rule.format is None:
            continue
        reader = _reader_name(rule)
        if reader == "relations":
            continue
        path = header_field_paths(reader, _selector_metadata(rule))[0]
        name = _column_name(path)
        previous = names.setdefault(name, (path, rule.format, reader))
        if previous[:2] != (path, rule.format):
            raise ValueError(
                f"Header SQL declaration collision: {name} has incompatible "
                "model declarations"
            )
        grouped.setdefault((path, name, rule.format, previous[2]), []).append(
            rule
        )
    return HeaderSchema(
        tuple(
            HeaderColumn(
                path,
                name,
                format_name,
                False,
                reader,
                tuple(sorted(set(column_rules), key=_rule_key)),
            )
            for (path, name, format_name, reader), column_rules in sorted(
                grouped.items(), key=lambda item: item[0][1]
            )
        )
    )


def header_schema_for_mode(
    mode: int,
    atom_rows: Sequence[Mapping[str, Any]],
    *,
    header_rules: Sequence[HeaderRule] | None = None,
) -> HeaderSchema:
    """Compile exactly the selected cold-start Header projection."""
    if mode == 1:
        return declared_header_schema(
            compile_header_rules(atom_rows)
            if header_rules is None
            else header_rules
        )
    if mode == 2:
        return infer_header_schema(atom_rows)
    raise ValueError("workbench.schema_mode must be 1 or 2")


def _source_key(row: Mapping[str, Any], index: int) -> str:
    path = row.get("source_path")
    return path if isinstance(path, str) and path else f"<row:{index}>"


def _contribution(row: Mapping[str, Any]) -> _Contribution | None:
    header = row.get("header_json")
    if not isinstance(header, Mapping):
        return None
    values: list[tuple[tuple[str, ...], str | None, bool]] = []
    direct: set[tuple[str, ...]] = set()
    _collect_contribution(header, values, direct)
    return _Contribution(tuple(values), frozenset(direct))


def _column_name(path: tuple[str, ...]) -> str:
    parts = []
    for part in path:
        normalized = _NAME.sub(
            "", _SEPARATORS.sub("_", part.casefold())
        ).strip("_")
        if not normalized:
            raise ValueError(
                f"Header SQL property has no usable name: {'.'.join(path)}"
            )
        parts.append(normalized)
    return "header." + ".".join(parts)
