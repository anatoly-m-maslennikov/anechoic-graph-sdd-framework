"""Use compiled lifecycle decisions with Current's carrier spelling."""

import json
import re
from functools import cache
from pathlib import Path

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

_TASK_TEMPLATES = {"task", "epic"}
_ISSUE_TEMPLATES = {"problem", "question", "code_spec_mismatch", "opportunity"}
_ASSET_TEMPLATES = {
    "analysis_report",
    "work_report",
    "work_log",
    "spec_proposal",
}


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class StatusMove:
    carrier_status: str
    archive_replaced_revisions: bool
    validate_revision: bool


@cache
def _compiled_roles():
    source = Path(__file__).with_name("studio_lifecycle_policy.json")
    try:
        policy = json.loads(source.read_text(encoding="utf-8"))
        roles = policy["roles"]
    except (OSError, KeyError, TypeError, ValueError) as error:
        raise RuntimeError(
            "Compiled Beta lifecycle policy is unavailable"
        ) from error
    if not isinstance(roles, dict) or not roles:
        raise RuntimeError("Compiled Beta lifecycle policy is invalid")
    return roles


def _role_policy(role):
    policy = _compiled_roles().get(role)
    if not isinstance(policy, dict):
        raise RuntimeError(f"Compiled Beta lifecycle policy lacks Role {role}")
    return policy


def _role(header):
    family = header["atom_family"]
    if family == "SPEC":
        return "Specification"
    if family == "PROJECT_CONFIG":
        return "Project Config"
    if family == "TKT":
        template = header.get("context", {}).get("template")
        token = (
            re.sub(r"[ -]", "_", template.lower())
            if isinstance(template, str)
            else None
        )
        if token in _TASK_TEMPLATES:
            return "Task"
        if token in _ISSUE_TEMPLATES:
            return "Issue"
        if token in _ASSET_TEMPLATES:
            return "Asset"
    raise ValueError("Native carrier has no recognized Atom Role")


def _model_status(role, token):
    if role in {"Task", "Issue", "Asset"} and token == "active":
        return "in_work"
    if role == "Asset" and token == "complete":
        return "done"
    return token


def status(carrier):
    return carrier.header["state"]["status"]


def version(carrier):
    return carrier.header["state"]["version"]


def is_epic(header):
    if header["atom_family"] != "TKT":
        return False
    context = header.get("context", {})
    return context.get("template") == "epic" or context.get(
        "label", ""
    ).lower() in {
        "epic",
        "sub-epic",
    }


def is_current(carrier):
    role = _role(carrier.header)
    return (
        _model_status(role, status(carrier))
        in _role_policy(role)["current_statuses"]
    )


def is_current_asset_editable(carrier):
    role = _role(carrier.header)
    current = _model_status(role, status(carrier))
    return (
        role == "Asset"
        and current in _role_policy(role)["current_statuses"]
        and current in _role_policy(role)["editable_statuses"]
    )


def check_transition(source, target):
    role = _role(source.header)
    current = status(source)
    moves = _role_policy(role)["moves"]
    move = moves.get(_model_status(role, current), {}).get(
        _model_status(role, target)
    )
    if move is None:
        raise ValueError(f"Transition {current} → {target} is unavailable")
    carrier_status = target
    if role in {"Task", "Issue", "Asset"} and target == "in_work":
        carrier_status = "active"
    if role == "Asset" and target == "done":
        carrier_status = "complete"
    return StatusMove(
        carrier_status,
        move["archive_replaced_revisions"],
        move["validate_revision"],
    )


def changed_header(header, target, *, owner=None):
    result = {**header}
    if owner is not None:
        result["container"] = {"atom": owner}
    result["state"] = {**header["state"], "status": target}
    return result


def exact_reference(header):
    state = header["state"]
    suffix = "-draft" if state["status"] == "draft" else ""
    return f"{header['atom_id']}@{state['version']}{suffix}"
