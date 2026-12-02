"""Types for declared Content schema rules."""

from collections.abc import Mapping
from typing import Any
from pydantic import ConfigDict
from pydantic.dataclasses import dataclass
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import matches_carrier_label  # fmt: skip


@dataclass(config=ConfigDict(strict=True, extra="forbid"), frozen=True)
class DeclarationSource:
    """One Current Declaration which contributed to the compiled schema."""

    reference: str | None
    version: int | None
    source_path: str | None

    def asset(self) -> dict[str, object]:
        return {
            "reference": self.reference,
            "version": self.version,
            "source_path": self.source_path,
        }


FormalStatement = tuple[str, DeclarationSource]


@dataclass(config=ConfigDict(strict=True, extra="forbid"), frozen=True)
class ContentRule:
    """A literal declared Content path and its narrow applicability."""

    path: tuple[str, ...]
    roles: frozenset[str] | None
    forms: frozenset[str] | None
    value_bearing: bool
    source: DeclarationSource
    prohibited: bool = False
    provenance: tuple[DeclarationSource, ...] = ()

    def applies(self, row: Mapping[str, Any]) -> bool:
        return (
            self.roles is None
            or matches_carrier_label(row.get("role"), self.roles)
        ) and (
            self.forms is None
            or matches_carrier_label(row.get("form"), self.forms)
        )


@dataclass(config=ConfigDict(strict=True, extra="forbid"), frozen=True)
class ContentColumn:
    """One declared scalar Markdown property exposed as a VARCHAR column."""

    path: tuple[str, ...]
    name: str
    rules: tuple[ContentRule, ...]

    def applies(self, row: Mapping[str, Any]) -> bool:
        return any(rule.applies(row) for rule in self.rules)


def _source(row: Mapping[str, Any]) -> DeclarationSource:
    reference = row.get("ref")
    atom_id = row.get("id")
    source_path = row.get("source_path")
    version = row.get("version")
    return DeclarationSource(
        reference
        if isinstance(reference, str)
        else atom_id
        if isinstance(atom_id, str)
        else None,
        version if type(version) is int else None,
        source_path if isinstance(source_path, str) else None,
    )
