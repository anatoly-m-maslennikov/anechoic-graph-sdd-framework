"""Plan companion moves while preserving descendant status."""

from .effects import Effect, carrier_effect
from .status_policy import changed_header, status


def companion_effects(
    reader,
    writer,
    original,
    target,
    header,
):
    records = {
        path: reader.read(path) if native else None
        for path, native in reader.companion(original.path)
    }
    if not records:
        return []
    old_root = original.path.with_suffix("")
    folders = {old_root: (target.with_suffix(""), header)}
    effects = []
    for path, child in records.items():
        parent = next(item for item in path.parents if item in folders)
        next_parent, parent_header = folders[parent]
        destination = next_parent / path.relative_to(parent)
        if child is None:
            if path != destination:
                effects.append(Effect(path, destination))
            continue
        new_header = _child_header(
            child, original, parent_header, parent == old_root
        )
        folders[path.with_suffix("")] = (
            destination.with_suffix(""),
            new_header,
        )
        if path != destination or new_header != child.header:
            effects.append(
                carrier_effect(child, destination, new_header, "moved")
            )
    return effects


def _child_header(child, original, parent_header, direct):
    header = child.header
    if direct and header.get("container") == {
        "atom": original.header["atom_id"]
    }:
        new_id = parent_header["atom_id"]
        if new_id != original.header["atom_id"]:
            return changed_header(header, status(child), owner=new_id)
    return header
