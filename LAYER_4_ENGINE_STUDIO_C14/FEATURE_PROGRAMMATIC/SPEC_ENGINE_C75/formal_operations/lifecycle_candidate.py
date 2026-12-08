"""Validate a proposed Atom against the admitted Model bindings."""

import ast
from datetime import datetime
import re

from markdown_it import MarkdownIt

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    native_ticket_asset,
)


_FAMILY = {"SPEC": ("S", "Specification"), "TKT": ("T", "Ticket")}
_STATUS_FALLBACK = {
    "SPEC": {"draft", "ready", "active", "archived"},
    "TKT": {
        "draft",
        "in_queue",
        "active",
        "done",
        "canceled",
        "resolved",
        "complete",
        "archived",
    },
}
_TYPED = {"manifest_node", "manifest_property", "manifest_relation"}
_LEGACY_TICKET_TEMPLATES = {
    "task",
    "problem",
    "question",
    "code_spec_mismatch",
    "opportunity",
}


def validate_lifecycle_candidate(model, header, content):
    family = header["atom_family"]
    marker, key = _FAMILY[family]
    identifier = header["atom_id"]
    if not re.fullmatch(rf"[A-Z][A-Z0-9]*-{marker}-[0-9]+", identifier):
        raise ValueError("Atom ID disagrees with its family")
    context = header["context"]
    template = context.get("template")
    state = header["state"]
    status = state["status"]
    bindings = model["bindings"]
    declarations = bindings["declarations"]
    scope = _template_scope(declarations, key, template)
    _validate_state(declarations, family, key, state)
    _validate_context(declarations, scope, family, header, status)
    _validate_relations(bindings, header.get("relations", {}))
    _validate_content(template, status, content)
    if template in _TYPED and status != "draft":
        from ..LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.manifest_compiler_CS1__shared import (
            validate_typed_lifecycle_candidate,
        )

        validate_typed_lifecycle_candidate(
            model["declarations"], header, content
        )
    return {"valid": True}


def _template_scope(declarations, key, template):
    if template is None:
        if key == "Specification":
            return None
        raise ValueError("A Ticket requires its admitted Template")
    if not isinstance(template, str) or not re.fullmatch(
        r"[A-Za-z0-9]+(?:[ _-][A-Za-z0-9]+)*", template
    ):
        raise ValueError("Invalid Template value")
    token = _token(template)
    alias = "task" if key == "Ticket" and token == "epic" else token
    matches = []
    for subject, entry in declarations:
        entity = entry["arguments"]
        if f"//{key}//" not in subject:
            continue
        if subject.endswith(".Header.Context.Template") and alias in map(
            _token, entity.get("allowed_values", ())
        ):
            matches.append(subject.removesuffix(".Header.Context.Template"))
        elif (
            ".Header" not in subject
            and entity.get("entity_class")
            and _token(entity.get("entity_name", "")) == alias
        ):
            matches.append(subject)
    scopes = set(matches)
    if not scopes:
        return _inherited_template_scope(declarations, key, alias)
    if len(scopes) != 1:
        raise ValueError(
            f"Template {template!r} is missing or ambiguous in the admitted Model"
        )
    return scopes.pop()


def _inherited_template_scope(declarations, key, template):
    """Use the legacy Ticket forms until C75 publishes subtype rules."""
    if (
        key == "Ticket"
        and template not in _LEGACY_TICKET_TEMPLATES
        and not native_ticket_asset(template)
    ):
        raise ValueError(
            f"Template {template!r} is missing in the admitted Model"
        )
    suffixes = (
        (f"//{key}.Header.Context.Template",)
        if key == "Ticket"
        else (
            "/Atom.Header.Context.Template",
            "//Atom.Header.Context.Template",
        )
    )
    for subject, entry in declarations:
        if subject.endswith(suffixes):
            prop = entry["arguments"]
            values = prop.get("allowed_values")
            if values is not None and template not in map(_token, values):
                continue
            if prop.get("value_format") in {"str", "str | None"}:
                return subject.removesuffix(".Header.Context.Template")
    raise ValueError(f"Template {template!r} is missing in the admitted Model")


def _token(name):
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def _validate_state(declarations, family, key, state):
    allowed = {
        value
        for subject, entry in declarations
        if subject.endswith(f"//{key}.Header.State.Status")
        for value in entry["arguments"].get("allowed_values", ())
    }
    if family == "TKT" and "backlog" in allowed:
        rename = {"backlog": "in_queue", "in_queue": "active"}
        allowed = {rename.get(value, value) for value in allowed}
    if state["status"] not in (allowed or _STATUS_FALLBACK[family]):
        raise ValueError("Status is outside the admitted Atom family")
    if type(state.get("version")) is not int or state["version"] < 1:
        raise ValueError("A carrier requires a positive Version")
    timestamp = state.get("updated_at")
    if (
        not isinstance(timestamp, str)
        or datetime.fromisoformat(timestamp).tzinfo is None
    ):
        raise ValueError("A carrier requires Updated At with a timezone")


def _validate_context(declarations, scope, family, header, status):
    owner = header.get("container")
    if not isinstance(owner, dict) or owner.keys() not in (
        {"atom"},
        {"component"},
    ):
        raise ValueError(
            "Container requires one admitted Component or Atom ID"
        )
    context = header["context"]
    required = "tier" if family == "SPEC" else "priority"
    if type(header.get(required)) is not int:
        raise ValueError(f"{family} requires an integer {required}")
    if family == "SPEC" and not isinstance(context.get("viewpoint"), str):
        raise ValueError("SPEC requires a Viewpoint")
    if status == "draft" or scope is None:
        return
    for subject, entry in declarations:
        if subject not in (
            scope + ".Header.Tier",
            scope + ".Header.Context.Viewpoint",
        ):
            continue
        allowed = entry["arguments"].get("allowed_values")
        field = (
            header["tier"]
            if subject.endswith(".Tier")
            else context.get("viewpoint")
        )
        if allowed and field not in allowed:
            raise ValueError(
                f"Header field violates the admitted Template: {subject}"
            )


def _validate_relations(bindings, relations):
    if not isinstance(relations, dict):
        raise ValueError("Relations must be a mapping")
    for name, items in relations.items():
        if name not in bindings["endpoints"]:
            raise ValueError(f"Unknown authored Relation: {name}")
        if (
            not isinstance(items, list)
            or not items
            or not all(isinstance(item, str) for item in items)
        ):
            raise ValueError(f"Relation {name} requires authored references")


def _validate_content(template, status, content):
    if not isinstance(content, str):
        raise ValueError("Atom Content must be Markdown")
    tokens = MarkdownIt("commonmark").parse(content)
    formal = [
        token
        for token in tokens
        if token.type == "fence"
        and token.info.strip() == "python anechoic-edsl"
    ]
    if template in _TYPED and status != "draft" and not formal:
        raise ValueError(
            "A published Model declaration requires a formal Python eDSL block"
        )
    for token in formal:
        ast.parse(token.content, mode="exec")
