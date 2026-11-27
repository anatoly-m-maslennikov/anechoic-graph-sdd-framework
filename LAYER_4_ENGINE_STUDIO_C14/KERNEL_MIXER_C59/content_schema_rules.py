"""Interpret declared Content statements as schema rules."""

import re
from .content_schema_types import ContentRule, DeclarationSource
from .declaration_cfel import (
    container as _container,
    filters as _filters,
    intersect_selectors,
    segments as _segments,
)


def _statement_rules(
    statement: str,
    source: DeclarationSource,
    inherited_roles: frozenset[str] | None,
    inherited_forms: frozenset[str] | None,
    provenance: tuple[DeclarationSource, ...],
) -> list[ContentRule]:
    if (
        not statement.startswith("Atom")
        or ";>" in statement
        or "((" in statement
    ):
        return []
    content = statement.find(".Content")
    if content < 0:
        return []
    prefix, tail = statement[:content], statement[content + len(".Content") :]
    segments, remainder = _segments(tail)
    if not segments:
        return []
    roles = intersect_selectors(_filters(prefix, "Role"), inherited_roles)
    forms = intersect_selectors(_filters(prefix, "Form"), inherited_forms)
    if segments[-1] in {"*", "**"}:
        if re.match(r"\s*\[\s*\]\s*\{\s*::\s*0\s*\}", remainder):
            return [
                ContentRule(
                    tuple(segments),
                    roles,
                    forms,
                    False,
                    source,
                    prohibited=True,
                    provenance=provenance,
                )
            ]
    return [
        ContentRule(
            tuple(segments),
            roles,
            forms,
            not _container(remainder),
            source,
            provenance=provenance,
        )
    ]
