"""Plan companion moves and recursive changes in the selected subtree."""

from collections import defaultdict

from ..ATOM_FILE_READER.atom_file_reader__pub import summary_line
from .effects import Effect, carrier_effect
from .status_policy import (
    TERMINAL_TICKET,
    check_promotion,
    changed_header,
    is_current,
    is_epic,
    is_planning,
    status,
    version,
)


def companion_effects(
    reader,
    writer,
    original,
    target,
    header,
    *,
    transition=None,
    database=None,
    validate=True,
):
    records = {
        path: reader.read(path) if native else None
        for path, native in reader.companion(original.path)
    }
    if not records:
        return []
    candidates = list(_live_carriers(records))
    if transition == "archived" and is_epic(original.header):
        if any(status(item) not in TERMINAL_TICKET for item in candidates):
            raise ValueError(
                "An Epic with a nonterminal descendant cannot be archived"
            )
    changes = _child_statuses(original.header, transition, candidates)
    old_root = original.path.with_suffix("")
    folders = {old_root: (target.with_suffix(""), header, original.header)}
    effects = []
    for path, child in records.items():
        parent = next(item for item in path.parents if item in folders)
        next_parent, parent_header, old_parent = folders[parent]
        destination = next_parent / path.relative_to(parent)
        if child is None:
            if path != destination:
                effects.append(Effect(path, destination))
            continue
        new_header = _child_header(
            child, original, parent_header, parent == old_root
        )
        kind = "moved"
        if path in changes:
            kind = changes[path]
            new_header, destination = _transition_child(
                writer,
                database,
                child,
                new_header,
                kind,
                (parent, old_parent["context"]),
                (next_parent, parent_header["context"]),
                validate=validate,
            )
        folders[path.with_suffix("")] = (
            destination.with_suffix(""),
            new_header,
            child.header,
        )
        if path != destination or new_header != child.header:
            effects.append(
                carrier_effect(child, destination, new_header, kind)
            )
    return effects


def _live_carriers(records):
    by_atom = defaultdict(list)
    for child in records.values():
        if child is not None and status(child) != "archived":
            by_atom[child.header["atom_id"]].append(child)
    for atom_id, group in by_atom.items():
        current = [child for child in group if is_current(child)]
        if len(current) > 1:
            raise ValueError(f"Ambiguous Current descendant: {atom_id}")
        yield current[0] if current else max(group, key=version)


def _child_statuses(parent, transition, candidates):
    """Plan child transitions. Replacement Drafts publish their effects."""
    if not is_planning(parent):
        return {}
    targets = {}
    for child in candidates:
        if not is_planning(child.header) or status(child) in TERMINAL_TICKET:
            continue
        if transition in {"done", "canceled"}:
            targets[child.path] = "canceled"
        elif status(child) == "draft" and child.header.get(
            "relations", {}
        ).get("IS_REPLACEMENT_FOR"):
            continue
        elif transition == "in_queue" and status(child) == "draft":
            targets[child.path] = "in_queue"
        elif transition == "active" and status(child) in {"draft", "in_queue"}:
            targets[child.path] = "active"
    return targets


def _transition_child(
    writer, database, child, header, target, old_owner, new_owner, *, validate
):
    title = summary_line(child.content)
    header = changed_header(header, target)
    if check_promotion(child, target):
        if validate:
            validator = database.template_validator(
                child.header["atom_family"],
                child.header["context"]["template"],
            )
            validator(child.header, child.content)
        expected = writer.destination(child.header, title, *old_owner)
        if expected.name != child.path.name:
            raise ValueError(
                f"Descendant filename disagrees with Header: {child.path}"
            )
        if validate:
            validator(header, child.content)
    return header, writer.destination(header, title, *new_owner)


def _child_header(child, original, parent_header, direct):
    header = child.header
    if direct and header.get("container") == {
        "atom": original.header["atom_id"]
    }:
        new_id = parent_header["atom_id"]
        if new_id != original.header["atom_id"]:
            return changed_header(header, status(child), owner=new_id)
    return header
