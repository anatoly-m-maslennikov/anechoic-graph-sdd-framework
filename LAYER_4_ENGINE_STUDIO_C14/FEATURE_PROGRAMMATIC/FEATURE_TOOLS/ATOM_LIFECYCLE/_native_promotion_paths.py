"""Validate and locate a new native Task Draft."""

from pathlib import Path
import re

from . import common


def _new_task_location(
    selection, target, draft, ticket_directory, draft_directory
):
    relative, digest = draft.get("source_path"), draft.get("_source_sha256")
    if (
        not isinstance(relative, str)
        or not isinstance(digest, str)
        or not re.fullmatch(r"[0-9a-f]{64}", digest)
    ):
        raise common.SourceChanged(
            "Draft capture lacks a valid path or digest."
        )
    relative = Path(relative)
    path = selection.root / relative
    root = (
        next(
            (
                selection.control_root / name
                for name in (ticket_directory, "001_TICKETS", "__TKT")
                if path.is_relative_to(selection.control_root / name)
            ),
            selection.control_root / ticket_directory,
        )
        / "TASKS"
    )
    if (
        not selection.root.is_absolute()
        or not selection.control_root.is_relative_to(selection.root)
        or selection.manifest_path.parent
        not in {selection.root, selection.control_root}
        or relative.is_absolute()
        or ".." in relative.parts
        or not path.is_relative_to(root)
        or path.parent.name not in {draft_directory, "000_draft"}
        or not re.fullmatch(
            re.escape(target["ref_id"]) + r"-.+--.+\.md", path.name
        )
    ):
        raise common.SourceChanged("Task Draft path is invalid.")
    root = (
        root
        if path.parent in {root / draft_directory, root / "000_draft"}
        else None
    )
    return path, root, digest
