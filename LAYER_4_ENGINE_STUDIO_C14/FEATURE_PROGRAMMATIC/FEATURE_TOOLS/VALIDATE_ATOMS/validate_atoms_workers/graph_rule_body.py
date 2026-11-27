"""Structural validation for the declared Graph Rule body carrier."""

from __future__ import annotations

from pydantic.dataclasses import dataclass
from typing import Any, cast

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from .check_support import Check
from ._graph_rule_carrier import _carrier_parts
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import (
        CEILINGS,
        CarrierError,
        SubjectNotationError,
        UniqueSafeLoader,
        check_yaml_resources,
        parse_subject_expression,
    )  # fmt: skip


_RULE_TYPES = {
    "whitelist",
    "blacklist",
    "cardinality",
    "value_constraint",
    "topology_constraint",
    "endpoint_constraint",
}


class _GraphRulePayload(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    graph_rule_type: str
    applies_to: dict[str, Any]
    condition: dict[str, Any]
    default_value: Any = None


class _WhitelistAppliesTo(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    relation_type: str


class _WhitelistCondition(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    source: list[str]
    target: list[str]


class _CardinalityAppliesTo(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    node: str
    relation_type: str
    direction: str


class _CardinalityCondition(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    other_endpoint: list[str]
    minimum: int = Field(ge=0)
    maximum: int | None = Field(ge=0)


@dataclass(
    config=ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True),
    frozen=True,
)
class ValidatedGraphRulePayload:
    summary: str
    operative_block: str
    operative_yaml: str
    payload: dict[str, Any]


def _mapping(value: object) -> bool:
    return isinstance(value, dict) and all(
        isinstance(key, str) for key in value
    )


def _valid_subjects(subjects: list[str]) -> bool:
    for subject in subjects:
        try:
            parse_subject_expression(subject, subject_profile="approved")
        except SubjectNotationError:
            return False
    return True


def _within_body_limit(body: str, check: Check) -> bool:
    if len(body) > CEILINGS["max_file_bytes"]:
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Graph Rule body exceeds the host parser byte ceiling.",
        )
        return False
    try:
        body_size = len(body.encode("utf-8"))
    except UnicodeEncodeError:
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Graph Rule body is not valid UTF-8 text.",
        )
        return False
    if body_size > CEILINGS["max_file_bytes"]:
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Graph Rule body exceeds the host parser byte ceiling.",
        )
        return False
    return True


def _parse_rule(payload: str, check: Check) -> dict[str, Any] | None:
    try:
        check_yaml_resources(payload)
        rule = yaml.load(payload, Loader=UniqueSafeLoader)
    except CarrierError, yaml.YAMLError, RuntimeError, ValueError:
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Graph Rule operative block must be safe, valid YAML.",
        )
        return None
    if not _mapping(rule):
        check.fail(
            "GRAPH_RULE_BODY", "body", "Graph Rule yaml must be one mapping."
        )
        return None
    return cast(dict[str, Any], rule)


def _validate_whitelist(rule: _GraphRulePayload, check: Check) -> None:
    try:
        applies_to = _WhitelistAppliesTo.model_validate(rule.applies_to)
        condition = _WhitelistCondition.model_validate(rule.condition)
    except ValidationError:
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Whitelist fields do not match the declared schema.",
        )
        return
    if not applies_to.relation_type.strip():
        check.fail(
            "GRAPH_RULE_BODY",
            "applies_to",
            "Whitelist relation_type must be a string.",
        )
    if not _valid_subjects(condition.source) or not _valid_subjects(
        condition.target
    ):
        check.fail(
            "GRAPH_RULE_BODY",
            "condition",
            "Whitelist source and target must use Subject notation.",
        )


def _validate_cardinality(
    rule: _GraphRulePayload, payload: dict[str, Any], check: Check
) -> None:
    if "default_value" in payload:
        check.fail(
            "GRAPH_RULE_BODY",
            "default_value",
            "Cardinality does not allow default_value.",
        )
        return
    try:
        applies_to = _CardinalityAppliesTo.model_validate(rule.applies_to)
        condition = _CardinalityCondition.model_validate(rule.condition)
    except ValidationError:
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Cardinality fields do not match the declared schema.",
        )
        return
    if not applies_to.node.strip() or not _valid_subjects([applies_to.node]):
        check.fail(
            "GRAPH_RULE_BODY",
            "applies_to.node",
            "Cardinality node must use Subject notation.",
        )
    if not applies_to.relation_type.strip():
        check.fail(
            "GRAPH_RULE_BODY",
            "applies_to.relation_type",
            "Cardinality relation_type must be nonempty.",
        )
    _validate_cardinality_limits(applies_to, condition, check)


def _validate_cardinality_limits(applies_to, condition, check):
    if applies_to.direction not in {"outgoing", "incoming"}:
        check.fail(
            "GRAPH_RULE_BODY",
            "applies_to.direction",
            "Cardinality direction must be outgoing or incoming.",
        )
    if not _valid_subjects(condition.other_endpoint):
        check.fail(
            "GRAPH_RULE_BODY",
            "condition.other_endpoint",
            "Cardinality endpoints must use Subject notation.",
        )
    if condition.maximum is not None and condition.maximum < condition.minimum:
        check.fail(
            "GRAPH_RULE_BODY",
            "condition.maximum",
            "Cardinality maximum must be at least minimum.",
        )


def validated_graph_rule_payload(
    body: str, check: Check
) -> ValidatedGraphRulePayload | None:
    """Return exact carrier text and parsed data for a supported rule."""
    if not _within_body_limit(body, check):
        return None
    parts = _carrier_parts(body, check)
    if parts is None:
        return None
    rule = _parse_rule(parts[2], check)
    if rule is None:
        return None
    try:
        payload_model = _GraphRulePayload.model_validate(rule)
    except ValidationError:
        check.fail(
            "GRAPH_RULE_BODY",
            "body",
            "Graph Rule yaml has an invalid top-level shape.",
        )
        return None
    if payload_model.graph_rule_type not in _RULE_TYPES:
        check.fail(
            "GRAPH_RULE_BODY",
            "graph_rule_type",
            "Graph Rule type must be one declared string.",
        )
        return None
    return _supported_rule(payload_model, rule, parts, check)


def _supported_rule(payload_model, rule, parts, check):
    summary, operative_block, operative_yaml = parts
    if payload_model.graph_rule_type == "cardinality":
        findings_before = len(check.findings)
        _validate_cardinality(payload_model, rule, check)
        if len(check.findings) > findings_before:
            return None
        return ValidatedGraphRulePayload(
            summary, operative_block, operative_yaml, rule
        )
    if payload_model.graph_rule_type != "whitelist":
        check.gap(
            "graph_rule_type",
            "The declared Graph Rule type has no complete structural schema "
            "for this validator.",
        )
        return None
    findings_before = len(check.findings)
    _validate_whitelist(payload_model, check)
    if len(check.findings) > findings_before:
        return None
    return ValidatedGraphRulePayload(
        summary, operative_block, operative_yaml, rule
    )


def validate_graph_rule_body(body: str, check: Check) -> None:
    """Check the carrier and supported Type shape, without evaluation."""
    validated_graph_rule_payload(body, check)
