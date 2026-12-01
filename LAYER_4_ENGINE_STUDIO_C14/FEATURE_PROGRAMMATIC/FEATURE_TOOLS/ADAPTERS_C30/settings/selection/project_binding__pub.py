"""Validate and rebind the Project selected for a runtime."""

from pathlib import Path
from copy import deepcopy
from dataclasses import replace
import re

from .native_project_selection import (
    rebind_native_selection,
    resolve_native_project,
)

_HEX = re.compile(r"[0-9a-f]{64}\Z")


def with_storage_defaults(selection, workbench, journal):
    if workbench is None and journal is None:
        return selection
    parameters = deepcopy(selection.parameters)
    runtime = parameters.setdefault("runtime", {})
    if isinstance(runtime, dict):
        console = (
            "iwe_console"
            if "iwe_console" in runtime or "workbench" not in runtime
            else "workbench"
        )
        for name, storage in ((console, workbench), ("journal", journal)):
            if storage is None:
                continue
            section = runtime.setdefault(name, {})
            if isinstance(section, dict):
                section.setdefault("storage", storage)
    return replace(selection, parameters=parameters)


def select_project(args, model):
    root = Path(args.project_root)
    control = Path(args.control_root)
    if (
        not root.is_absolute()
        or str(root) != args.project_root
        or root.resolve(strict=True) != root
        or root.is_symlink()
        or control.is_absolute()
        or len(control.parts) != 1
        or control.as_posix() != args.control_root
        or _HEX.fullmatch(args.instance_id) is None
        or _HEX.fullmatch(args.manifest_sha256) is None
    ):
        raise ValueError("Invalid Project binding")
    selection = resolve_native_project(
        root,
        args.control_root,
        validate_manifest=model.validate_manifest,
        require_atom_state=model.requires_atom_state,
        require_atom_header=model.requires_atom_header,
        require_manifest_summary=model.declares_summary("Project Manifest"),
    )
    if selection.root != root or selection.control_relative != control:
        raise ValueError("Project binding changed")
    if selection.manifest_sha256 != args.manifest_sha256:
        raise ValueError("Project binding changed")
    return rebind_native_selection(
        selection, args.instance_id, host_root=args.host_project_root
    )
