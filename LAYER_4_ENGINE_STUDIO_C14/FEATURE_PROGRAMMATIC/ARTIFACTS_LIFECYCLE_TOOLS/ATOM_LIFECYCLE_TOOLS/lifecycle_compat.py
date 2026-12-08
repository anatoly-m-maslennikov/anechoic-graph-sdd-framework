"""Translate existing Atom lifecycle arguments to the new Tool contracts."""

import re

CREATE = "atom_lifecycle_create_update_atom"
CHANGE = "atom_lifecycle_change_atom_status"
CREATE_ASSET = "atom_lifecycle_create_asset"
EDIT_ASSET = "atom_lifecycle_direct_update"

_TICKETS = {
    "task",
    "epic",
    "problem",
    "question",
    "code_spec_mismatch",
    "opportunity",
    "analysis_report",
    "work_report",
    "work_log",
    "spec_proposal",
}
_ASSETS = {"analysis_report", "work_report", "work_log", "spec_proposal"}
_PROJECT_TIERS = {"axiom": 0, "project_contract": 0, "applicable_principle": 2}


def translate(name, arguments):
    if name in {"atom_lifecycle_create_draft", "atom_lifecycle_update"}:
        return CREATE, _draft_arguments(arguments)
    if name == CREATE_ASSET:
        return CREATE_ASSET, _new_atom(arguments["newAtom"], asset=True)
    if name == EDIT_ASSET:
        edit = _asset_edit(arguments)
        if edit["atom_id"].endswith("-draft"):
            return CREATE, {**edit, "edit": True}
        return EDIT_ASSET, edit
    reference = _target(arguments["target"])
    target = arguments.get("targetStatus")
    if name == "atom_lifecycle_archive":
        target = "archived"
    elif name == "atom_lifecycle_promote_draft" and target is None:
        target = "in_queue" if "-T-" in reference else "active"
    if not isinstance(target, str):
        raise ValueError("A target Status is required")
    target = _token(target)
    if target == "backlog":
        target = "in_queue"
    return CHANGE, {"atom_id": reference, "target_status": target}


def _draft_arguments(arguments):
    if "newAtom" in arguments:
        if len(arguments) != 1:
            raise ValueError("Choose a new Atom or one existing revision")
        return _new_atom(arguments["newAtom"])
    if ("target" in arguments) == ("sourceCurrent" in arguments):
        raise ValueError("Choose one source or exact Draft")
    edit = "target" in arguments
    selector = arguments["target" if edit else "sourceCurrent"]
    changes = arguments.get("changes", {})
    if not isinstance(changes, dict) or changes.keys() - {
        "body",
        "removeRelations",
    }:
        raise ValueError("Unsupported Draft change fields")
    fields = {"atom_id": _target(selector), "edit": edit}
    if "body" in changes:
        fields["content"] = changes["body"]
    if "removeRelations" in changes:
        fields["remove_relations"] = changes["removeRelations"]
    if "expectedUpdatedAt" in arguments:
        fields["expected_updated_at"] = arguments["expectedUpdatedAt"]
    return fields


def _new_atom(raw, *, asset=False):
    if not isinstance(raw, dict):
        raise ValueError("New Atom must be an object")
    allowed = {
        "template",
        "container",
        "viewpoint",
        "tier",
        "body",
        "summary",
        "label",
        "priority",
        "relations",
        "concern",
    }
    if raw.keys() - allowed:
        raise ValueError("Unsupported new Atom fields")
    authored_template = raw.get("template")
    template = _token(authored_template) if authored_template else None
    if asset and template not in _ASSETS:
        raise ValueError("Create Asset requires a Ticket Asset Template")
    family = "TKT" if template in _TICKETS else "SPEC"
    context = {
        key: raw[key] for key in ("template", "viewpoint", "label") if key in raw
    }
    if family == "TKT":
        context["template"] = template
    header = {
        "atom_family": family,
        "container": raw.get("container", {"component": "C00"}),
        "context": context,
        **{
            key: raw[key]
            for key in ("priority", "relations", "concern")
            if key in raw
        },
    }
    if family == "SPEC":
        header["tier"] = raw.get("tier", _PROJECT_TIERS.get(template, 2))
    return {
        "header": header,
        **({"content": raw["body"]} if "body" in raw else {}),
        **({"summary": raw["summary"]} if "summary" in raw else {}),
    }


def _token(value):
    if not isinstance(value, str):
        raise ValueError("Expected a text Template or Status value")
    return re.sub(r"[\s-]+", "_", value.casefold().strip())


def _target(target):
    if not isinstance(target, dict) or target.keys() - {"ref_id", "version"}:
        raise ValueError("Supply an Atom ref_id and optional Version")
    ref = target.get("ref_id")
    if not isinstance(ref, str) or not ref:
        raise ValueError("Missing Atom reference")
    version = target.get("version")
    if version is not None:
        if type(version) is not int or version < 1:
            raise ValueError("Version must be a positive integer")
        base, separator, qualifier = ref.partition("@")
        if separator and qualifier.removesuffix("-draft") != str(version):
            raise ValueError("Reference and Version disagree")
        if not separator:
            return f"{base}@{version}"
    return ref


def _asset_edit(arguments):
    changes = arguments["changes"]
    if not isinstance(changes, dict) or set(changes) != {"body"}:
        raise ValueError("Edit one Current Asset body")
    return {
        "atom_id": _target(arguments["target"]),
        "content": changes["body"],
    }


def compatibility_receipt(original, translated, arguments, receipt):
    if translated == CREATE:
        if arguments.get("edit"):
            return {"status": "completed", "artifact": receipt}
        return {
            "status": "draft_created"
            if original == "atom_lifecycle_update"
            else "completed",
            "savedDraft": receipt,
        }
    if translated == EDIT_ASSET:
        return {"status": "completed", "artifact": receipt}
    return {"status": "completed", "artifact": receipt["saved"]}
