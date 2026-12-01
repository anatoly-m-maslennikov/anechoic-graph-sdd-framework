"""Status rules for native SPEC and Ticket carriers."""

import re

PUBLISHED_TICKET = {"in_queue", "active"}
TERMINAL_TICKET = {"done", "canceled", "resolved", "complete"}
PLANNING_TEMPLATES = {"task", "epic"}
ASSET_TEMPLATES = {
    "analysis_report",
    "work_report",
    "work_log",
    "spec_proposal",
}
_SPEC_TRANSITIONS = {"draft": {"ready", "active"}, "ready": {"active"}}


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


def is_planning(header):
    return (
        header["atom_family"] == "TKT"
        and header.get("context", {}).get("template") in PLANNING_TEMPLATES
    )


def is_current(carrier):
    if carrier.header["atom_family"] == "SPEC":
        return status(carrier) == "active"
    return status(carrier) not in {"draft", "archived"}


def publishing(source, target):
    if source.header["atom_family"] == "SPEC":
        return target == "active"
    return status(source) == "draft" and target in PUBLISHED_TICKET


def check_promotion(source, target):
    return publishing(source, target) or (status(source), target) in {
        ("draft", "ready"),
        ("in_queue", "active"),
    }


def check_transition(source, target):
    current = status(source)
    if target == "archived" and current != "archived":
        return
    if source.header["atom_family"] == "SPEC":
        allowed = _SPEC_TRANSITIONS.get(current, set())
    else:
        allowed = _ticket_transitions(source, current)
    if target not in allowed:
        raise ValueError(f"Transition {current} → {target} is unavailable")


def _ticket_transitions(source, current):
    if current == "draft":
        return PUBLISHED_TICKET
    if current == "in_queue":
        return {"active"}
    if current in TERMINAL_TICKET:
        return {"active"} if is_planning(source.header) else set()
    if current != "active":
        return set()
    if is_planning(source.header):
        return {"done", "canceled"}
    template = re.sub(
        r"[ -]", "_", source.header["context"]["template"]
    ).lower()
    if template in ASSET_TEMPLATES:
        if "component" in source.header["container"]:
            return {"complete"}
        return set()
    return {"resolved", "canceled"}


def changed_header(header, target, *, version=None, atom_id=None, owner=None):
    result = {**header}
    if atom_id is not None:
        result["atom_id"] = atom_id
    if owner is not None:
        result["container"] = {"atom": owner}
    state = {**header["state"], "status": target}
    if version is not None:
        state["version"] = version
    result["state"] = state
    return result


def exact_reference(header):
    state = header["state"]
    suffix = "-draft" if state["status"] == "draft" else ""
    return f"{header['atom_id']}@{state['version']}{suffix}"
