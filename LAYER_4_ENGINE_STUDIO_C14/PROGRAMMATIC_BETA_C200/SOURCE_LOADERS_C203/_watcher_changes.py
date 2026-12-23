"""Project the shared C30 watcher's events into C211's admitted path vocabulary.

The serving owner retains the watcher, batch/generation cursors, and settlement
state. This projection does not consume events, grant access, or retry work.
"""

from pathlib import Path, PurePosixPath

from .ANECHOIC_LOADER_C211.load_anechoic._types import Change


def anechoic_changes(project_root, admitted_roots, events, *, project_declaration=None):
    root = Path(project_root)
    roots = tuple(Path(item) for item in admitted_roots)
    exact = None if project_declaration is None else Path(project_declaration)
    if (not root.is_absolute() or ".." in root.parts
            or any(not item.is_absolute() or ".." in item.parts or not item.is_relative_to(root)
                   for item in roots)):
        raise ValueError("Watcher roots must already be canonical Project paths")

    def carrier(relative):
        if relative is None:
            return None
        relative_path = PurePosixPath(relative)
        if relative_path.is_absolute() or ".." in relative_path.parts or relative_path.as_posix() != relative:
            raise ValueError("Noncanonical watcher event path")
        path = root.joinpath(*relative_path.parts)
        if path.suffix.lower() == ".md" and (path == exact or any(path.is_relative_to(item) for item in roots)):
            return str(path)
        return None

    changes = []
    for event in events:
        operation = event["operation"]
        raw_old, raw_new = event["old_path"], event["new_path"]
        if operation in ("create", "update") and raw_old is None and raw_new is not None:
            if (new := carrier(raw_new)) is not None:
                changes.append(Change("created" if operation == "create" else "changed", new))
        elif operation == "remove" and raw_old is not None and raw_new is None:
            if (old := carrier(raw_old)) is not None:
                changes.append(Change("removed", old))
        elif operation in ("rename", "move") and raw_old is not None and raw_new is not None:
            old, new = carrier(raw_old), carrier(raw_new)
            if old is not None and new is not None:
                changes.append(Change("renamed", old, new))
            elif old is not None:
                changes.append(Change("removed", old))
            elif new is not None:
                changes.append(Change("created", new))
        else:
            raise ValueError("Malformed shared watcher event")
    return tuple(changes)
