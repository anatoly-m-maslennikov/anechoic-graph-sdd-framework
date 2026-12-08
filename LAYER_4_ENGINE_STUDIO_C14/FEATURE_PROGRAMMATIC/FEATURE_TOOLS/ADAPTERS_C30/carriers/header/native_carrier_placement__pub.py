"""Pure projection of authored native carrier fields into a Markdown path."""

from collections.abc import Mapping
from pathlib import Path
import re
import unicodedata as unicodedata

from ...carriers.header.native_carrier_header__pub import native_header_view
from ...carriers.header.native_carrier_filename import (
    _ASSETS as _ASSETS,
    _slug as _slug,
    _token as _token,
    _revision_marker as _revision_marker,
    _validate_placement_status as _validate_placement_status,
    native_ticket_asset as native_ticket_asset,
    native_ticket_label as native_ticket_label,
    project_goal_filename as project_goal_filename,
)


DRAFT_DIRECTORY = "01_draft"
ARCHIVE_DIRECTORY = "09_archived"
READY_DIRECTORY = "02_ready"
COMPLETE_DIRECTORY = "08_complete"
TICKET_DIRECTORY = "__TICKETS"
PROJECT_CONFIG_DIRECTORY = "__PROJECT_CONFIG"
CUSTOM_MODEL_DIRECTORY = "CUSTOM_MODEL"

_VIEWPOINT_LAYOUT = "_{viewpoint}/{subviewpoints}"
_DEFAULT_SPEC_LAYOUT = {
    "0": ".",
    "1": "01_TIER_1_ARCHITECTURE",
    "2+": _VIEWPOINT_LAYOUT,
}
_TKT_BRANCH = {
    "task": "TASKS",
    "epic": "TASKS",
    "problem": "ISSUES",
    "question": "ISSUES",
    "code_spec_mismatch": "ISSUES",
    "opportunity": "ISSUES",
}


def spec_viewpoint_directories(viewpoint):
    if not isinstance(viewpoint, str):
        raise ValueError("Authored SPEC Viewpoint is required")
    parts = viewpoint.split("/")
    if any(not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", part) for part in parts):
        raise ValueError("Invalid SPEC Viewpoint")
    return (f"_{parts[0].upper()}", *(part.upper() for part in parts[1:]))


def spec_folder_layout(parameters=None):
    "Read the Tier layout, with defaults for Projects without a declaration."
    project = (parameters or {}).get("project", {})
    if not isinstance(project, Mapping) or "folder_layout" not in project:
        return _DEFAULT_SPEC_LAYOUT.copy()
    folders = project["folder_layout"]
    layout = (
        folders.get("active_spec_by_tier")
        if isinstance(folders, Mapping)
        else None
    )
    tier_one = layout.get("1") if isinstance(layout, Mapping) else None
    if (
        not isinstance(tier_one, str)
        or re.fullmatch(r"01_[A-Z][A-Z0-9_]*", tier_one) is None
        or re.search(r"_C[0-9]+$", tier_one) is not None
        or tier_one.casefold() == DRAFT_DIRECTORY
        or len(tier_one) > 255
        or layout != {**_DEFAULT_SPEC_LAYOUT, "1": tier_one}
    ):
        raise ValueError(
            (
                "Invalid Project Manifest project.folder_layout.active_spec_by"
                "_tier"
            )
        )
    return dict(layout)


def component_manifest_parent(source_path, parameters=None):
    """Return the owning directory of a control-relative Component Manifest."""
    parent = source_path.parent
    return (
        parent.parent
        if parent.name in {"_SPEC", spec_folder_layout(parameters)["1"]}
        else parent
    )


def active_spec_directories(
    tier, viewpoint_directories, *, parameters=None, atom_owned=False
):
    if atom_owned:
        return viewpoint_directories
    if tier == -1:
        return ()
    layout = spec_folder_layout(parameters)
    folder = layout.get(str(tier), layout["2+"])
    if folder == ".":
        return ()
    if folder == _VIEWPOINT_LAYOUT:
        return viewpoint_directories
    return (folder,)


def _carrier_placement(
    family,
    header,
    context,
    status,
    revision,
    marker,
    project_root,
    root,
    owner_directory,
    owner_template,
    atom_owned,
    parameters,
):
    if family == "SPEC":
        root, stem = _spec_placement(
            header,
            context,
            status,
            revision,
            marker,
            project_root,
            owner_directory,
            atom_owned,
            parameters,
        )
    else:
        root, stem = _other_placement(
            family,
            context,
            status,
            revision,
            marker,
            root,
            owner_directory,
            owner_template,
            atom_owned,
        )
    return root, stem


def native_carrier_path(
    header,
    summary,
    *,
    project_root,
    owner_directory,
    owner_template=None,
    parameters=None,
):
    """Project a path without filesystem access.

    owner_directory is the Component directory or Atom companion directory.
    For Atom-owned TKT, owner_template is the owner's template.
    project_root is resolved; parameters come from the Project Manifest.
    The caller checks paths and collisions. Unknown templates need rules.
    """
    view = native_header_view(header)
    family = view.get("atom_family")
    if family not in {"SPEC", "PROJECT_CONFIG", "TKT"}:
        raise ValueError("An authored native Atom Family is required")
    atom_id = view["identity"]["atom_id"]
    context, state = view["context"], view["state"]
    status, version = state["status"].lower(), state["version"]
    _validate_placement_status(family, status)
    revision, marker = _revision_marker(
        status, atom_id, version, DRAFT_DIRECTORY, ARCHIVE_DIRECTORY
    )
    root = Path(project_root)
    atom_owned = "atom" in context["container"]
    if atom_owned and owner_directory is None:
        raise ValueError("Resolved Atom companion directory is required")
    root, stem = _carrier_placement(
        family,
        header,
        context,
        status,
        revision,
        marker,
        project_root,
        root,
        owner_directory,
        owner_template,
        atom_owned,
        parameters,
    )
    return root / (stem + "--" + _slug(summary) + ".md")


def _spec_placement(
    header,
    context,
    status,
    revision,
    marker,
    project_root,
    owner_directory,
    atom_owned,
    parameters,
):
    if owner_directory is None:
        raise ValueError("Resolved Component directory is required")
    tier = header.get("tier", context.get("tier"))
    root = Path(
        project_root if tier == -1 and not atom_owned else owner_directory
    )
    if (
        status == "active"
        and tier == -1
        and context.get("container") == {"component": "C00"}
        and context.get("template") in {"project_manifest", "project_goal"}
    ):
        root = root.parent
    viewpoint = context.get("viewpoint")
    viewpoint_directories = spec_viewpoint_directories(viewpoint)
    stem = marker + "-" + viewpoint.rsplit("/", 1)[-1].upper()
    if context.get("template"):
        stem += "-" + _token(context["template"])
    if revision:
        root /= revision
    elif status == "ready":
        root /= READY_DIRECTORY
    else:
        root = root.joinpath(
            *active_spec_directories(
                tier,
                viewpoint_directories,
                parameters=parameters,
                atom_owned=atom_owned,
            )
        )
    return root, stem


def _ticket_root(
    root, key, status, revision, owner_directory, owner_template, atom_owned
):
    branch = "ASSETS" if key in _ASSETS else _TKT_BRANCH.get(key)
    if branch is None:
        raise ValueError("Unsupported TKT Template")
    if atom_owned and owner_template is None:
        raise ValueError(
            "Resolve the authored Atom owner before deriving its path"
        )
    if (
        atom_owned
        and key in _ASSETS
        and owner_template not in {"task", "epic"}
    ):
        raise ValueError("An Asset can only be bound to a planning Ticket")
    if atom_owned:
        root = Path(owner_directory)
        if key in _ASSETS:
            root /= "ASSETS"
    else:
        root = root / TICKET_DIRECTORY / branch
    if status == "complete":
        if branch != "ASSETS" or atom_owned:
            raise ValueError("Only detached Assets use Complete placement")
        root /= COMPLETE_DIRECTORY
    elif not revision and status not in {"active", "in_queue"}:
        root /= status
    return root


def _other_placement(
    family,
    context,
    status,
    revision,
    marker,
    root,
    owner_directory,
    owner_template,
    atom_owned,
):
    template = context.get("template")
    if family == "PROJECT_CONFIG":
        root = (
            Path(owner_directory)
            if atom_owned
            else root / PROJECT_CONFIG_DIRECTORY
        )
        if template == "model_manifest":
            if context["container"] != {"component": "C00"}:
                raise ValueError(
                    "Model Manifest requires the Project Component"
                )
            root /= CUSTOM_MODEL_DIRECTORY
    if family == "PROJECT_CONFIG" and status == "draft" and not template:
        return root / DRAFT_DIRECTORY, marker
    if not template:
        raise ValueError("Authored Template is required")
    key = _token(template).lower()
    label = context.get("label") if family == "TKT" else None
    stem = marker + "-" + _token(label or template)
    if family == "TKT":
        root = _ticket_root(
            root,
            key,
            status,
            revision,
            owner_directory,
            owner_template,
            atom_owned,
        )
    if revision:
        root /= revision
    return root, stem
