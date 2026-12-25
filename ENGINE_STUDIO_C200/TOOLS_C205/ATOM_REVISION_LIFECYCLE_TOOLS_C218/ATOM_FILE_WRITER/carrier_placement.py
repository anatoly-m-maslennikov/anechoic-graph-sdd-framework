"""Derive native carrier paths from the admitted Header and owner."""

import re


_TICKET_BRANCHES = {
    "task": "TASKS",
    "epic": "TASKS",
    "problem": "ISSUES",
    "question": "ISSUES",
    "code_spec_mismatch": "ISSUES",
    "opportunity": "ISSUES",
    "analysis_report": "ASSETS",
    "work_report": "ASSETS",
    "work_log": "ASSETS",
    "spec_proposal": "ASSETS",
}


_REVISION_DIRS = {
    "draft": "01_draft",
    "ready": "02_ready",
    "archived": "09_archived",
}


def carrier_destination(
    root,
    control_root,
    tier_one,
    header,
    summary,
    owner_directory,
    owner,
):
    state = header["state"]
    status = state["status"]
    ref = header["atom_id"]
    if status in {"draft", "archived"}:
        ref += f"@{state['version']}"
        if status == "draft":
            ref += "-draft"
    context = header.get("context", {})
    template = context.get("template")
    if header["atom_family"] == "SPEC":
        viewpoint = context.get("viewpoint")
        if not isinstance(viewpoint, str) or not re.fullmatch(
            r"[A-Za-z][\w]*(?:/[A-Za-z][\w]*)*", viewpoint, re.ASCII
        ):
            raise ValueError("SPEC requires a valid Viewpoint")
        parts = [_token(viewpoint.rsplit("/", 1)[-1])]
        if template is not None:
            parts.append(_token(template))
        directory = _spec_directory(
            root, tier_one, header, owner_directory, owner, viewpoint
        )
    else:
        template = _token(template).lower()
        label = context.get("label") or _default_label(template, owner)
        parts = [_token(label)]
        directory = _ticket_directory(
            control_root, template, owner_directory, owner
        )
    subfolder = _REVISION_DIRS.get(status)
    if subfolder is None and header["atom_family"] == "TKT":
        subfolder = "08_complete" if status == "complete" else status
        if status == "active":
            subfolder = None
    if subfolder is not None:
        directory /= subfolder
    slug = re.sub(r"[^A-Za-z0-9]+", "-", summary).strip("-").lower()
    if not slug:
        raise ValueError("Summary requires an ASCII filename slug")
    return directory / f"{ref}-{'-'.join(parts)}--{slug}.md"


def _spec_directory(root, tier_one, header, owner_directory, owner, viewpoint):
    if header["state"]["status"] != "active":
        return owner_directory
    tier = header.get("tier")
    if tier == -1:
        return root
    if owner is None and tier == 0:
        return owner_directory
    if owner is None and tier == 1:
        return owner_directory / tier_one
    first, *sub_viewpoints = viewpoint.upper().split("/")
    return owner_directory.joinpath("_" + first, *sub_viewpoints)


def _token(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"[A-Za-z0-9]+(?:[ _-][A-Za-z0-9]+)*", value
    ):
        raise ValueError(f"Invalid native filename token: {value!r}")
    return re.sub(r"[ _-]", "_", value).upper()


def _default_label(template, owner):
    if owner:
        epic = owner.get("template") == "epic" or owner.get(
            "label", ""
        ).lower() in {
            "epic",
            "sub-epic",
        }
        if template == "epic" and epic:
            return "sub-epic"
        if template == "task" and owner.get("template") == "task" and not epic:
            return "subtask"
    return template


def _ticket_directory(control_root, template, owner_directory, owner):
    branch = _TICKET_BRANCHES.get(template)
    if branch is None:
        raise ValueError(f"Unknown Ticket draft placement for {template!r}")
    if owner is None:
        return control_root / "__TICKETS" / branch
    if branch == "ASSETS":
        return owner_directory / "ASSETS"
    return owner_directory
