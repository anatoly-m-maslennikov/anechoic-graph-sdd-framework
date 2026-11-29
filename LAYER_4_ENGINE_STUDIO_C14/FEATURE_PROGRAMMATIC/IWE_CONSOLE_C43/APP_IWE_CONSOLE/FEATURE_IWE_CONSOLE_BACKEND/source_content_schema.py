"""Retain the compiled Content schema used to validate changed source Atoms."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (
    ContentSchema,
    FormalStatement,
    content_schema_from_statements,
    declaration_statements,
)


class SourceContentSchema:
    "Keep Content declarations in memory; source files remain authoritative."

    def __init__(self, schema: ContentSchema | None = None) -> None:
        self.schema = schema
        self._contributions: dict[str, tuple[FormalStatement, ...]] = {}
        self._rows: dict[str, Mapping[str, Any]] = {}
        self._bindings: dict[str, set[str]] = {}

    def reset(self) -> None:
        self.schema = None
        self._contributions.clear()
        self._rows.clear()
        self._bindings.clear()

    def rebuild(
        self, rows: Iterable[Mapping[str, Any]]
    ) -> dict[str, ValueError]:
        "Compile valid rows, excluding only rows with duplicate declared headings."
        remaining = list(rows)
        errors: dict[str, ValueError] = {}
        while True:
            from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
                ADAPTERS_C30__shared \
                import bindings_from_workbench_rows  # fmt: skip

            bindings = bindings_from_workbench_rows(remaining)
            contributions = declaration_contributions(
                {**row, "_model_class_bindings": bindings} for row in remaining
            )
            schema = content_schema_from_statements(
                statement
                for statements in contributions.values()
                for statement in statements
            )
            invalid = self.validation_errors(remaining, schema)
            if not invalid:
                self.schema = schema
                self._contributions = contributions
                self._rows = {
                    path: row
                    for row in remaining
                    if (path := source_path(row)) is not None
                }
                self._bindings = bindings
                return errors
            errors.update(invalid)
            remaining = [
                row for row in remaining if source_path(row) not in invalid
            ]

    def changes_schema(
        self, rows: Mapping[str, Mapping[str, Any] | None]
    ) -> bool:
        "Compare only changed declaration rules, not declaration provenance."
        if self.schema is None:
            return True
        try:
            schema, _contributions = self._candidate(rows)
        except ValueError:
            return True
        return schema.shape != self.schema.shape

    def update(self, rows: Mapping[str, Mapping[str, Any] | None]) -> bool:
        "Commit changed declaration provenance unless its schema shape changed."
        if self.schema is None:
            return True
        try:
            schema, contributions = self._candidate(rows)
        except ValueError:
            return True
        if schema.shape != self.schema.shape:
            return True
        self.schema = schema
        self._contributions = contributions
        for path, row in rows.items():
            if row is None:
                self._rows.pop(path, None)
            else:
                self._rows[path] = row
        from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
            ADAPTERS_C30__shared \
            import bindings_from_workbench_rows  # fmt: skip

        self._bindings = bindings_from_workbench_rows(self._rows.values())
        return False

    def _candidate(
        self,
        rows: Mapping[str, Mapping[str, Any] | None],
    ) -> tuple[ContentSchema, dict[str, tuple[FormalStatement, ...]]]:
        assert self.schema is not None
        from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
            ADAPTERS_C30__shared \
            import bindings_from_workbench_rows  # fmt: skip

        combined = dict(self._rows)
        for path, row in rows.items():
            if row is None:
                combined.pop(path, None)
            else:
                combined[path] = row
        bindings = bindings_from_workbench_rows(combined.values())
        if bindings != self._bindings:
            contributions = declaration_contributions(
                {**row, "_model_class_bindings": bindings}
                for row in combined.values()
            )
            schema = content_schema_from_statements(
                statement
                for items in contributions.values()
                for statement in items
            )
            return schema, contributions
        contributions = updated_declarations(
            self._contributions,
            {
                path: (
                    {**row, "_model_class_bindings": bindings}
                    if row is not None
                    else None
                )
                for path, row in rows.items()
            },
        )
        if contributions is self._contributions:
            return self.schema, contributions
        schema = content_schema_from_statements(
            statement
            for statements in contributions.values()
            for statement in statements
        )
        return schema, contributions

    def validation_errors(
        self,
        rows: Iterable[Mapping[str, Any]],
        schema: ContentSchema | None = None,
    ) -> dict[str, ValueError]:
        active_schema = schema or self.schema
        if active_schema is None:
            return {}
        errors: dict[str, ValueError] = {}
        for row in rows:
            path = source_path(row)
            if path is None:
                continue
            try:
                active_schema.validate(row)
            except ValueError as error:
                errors[path] = error
        return errors


def source_path(row: Mapping[str, Any]) -> str | None:
    value = row.get("source_path")
    return value if isinstance(value, str) else None


def declaration_contributions(
    rows: Iterable[Mapping[str, Any]],
) -> dict[str, tuple[FormalStatement, ...]]:
    return {
        path: statements
        for row in rows
        if (path := source_path(row)) is not None
        and (statements := declaration_statements(row))
    }


def updated_declarations(
    current: dict[str, tuple[FormalStatement, ...]],
    rows: Mapping[str, Mapping[str, Any] | None],
) -> dict[str, tuple[FormalStatement, ...]]:
    """Keep the existing model unchanged on ordinary Atom edits."""
    updated = current
    for path, row in rows.items():
        statements = declaration_statements(row)
        if statements == current.get(path, ()):
            continue
        if updated is current:
            updated = dict(current)
        if statements:
            updated[path] = statements
        else:
            updated.pop(path, None)
    return updated
