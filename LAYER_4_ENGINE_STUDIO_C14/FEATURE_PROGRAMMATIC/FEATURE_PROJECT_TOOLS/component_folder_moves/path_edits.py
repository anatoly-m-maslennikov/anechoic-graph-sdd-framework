"""Stage file edits for exact Component path and import segments."""

from datetime import datetime, timezone
from pathlib import PurePosixPath
import posixpath
import re

import yaml


_LINK = re.compile(rb"(?<=\]\()([^\s)#]+)")
_HISTORY = {"09_archived", "_journal", "_migration", ".anechoic_runtime"}
_TEXT_FILES = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".svelte",
    ".md",
    ".yaml",
    ".yml",
    ".toml",
    ".json",
    ".sh",
    ".mjs",
    "",
}


def _edit_atom(data, original, *, ticket):
    _, sep, header_bytes = original.partition(b"---\n")
    header_bytes, end, _ = header_bytes.partition(b"\n---\n")
    if not sep or not end:
        return None
    try:
        header = yaml.safe_load(header_bytes)
    except yaml.YAMLError:
        return None
    if not isinstance(header, dict) or "atom_family" not in header:
        return data
    state = header.get("state") or {}
    status = state.get("status")
    if status != "draft" and not (
        ticket
        and header["atom_family"] == "TKT"
        and status in {"active", "in_queue", "ready"}
    ):
        return None
    now = datetime.now(timezone.utc).isoformat()
    return re.sub(
        rb"(?m)^  updated_at: .+$",
        f"  updated_at: '{now}'".encode(),
        data,
        count=1,
    )


def _renames(moves):
    names = {}
    for source, destination in moves:
        pairs = [(source.as_posix(), destination.as_posix())]
        if source.name != destination.name:
            pairs.append((source.name, destination.name))
        if all(
            part.isidentifier() for part in (*source.parts, *destination.parts)
        ):
            pairs.append((".".join(source.parts), ".".join(destination.parts)))
        for old, new in pairs:
            if names.setdefault(old, new) != new:
                raise ValueError(f"Ambiguous Component path: {old}")
    return names


def _relative_link(match, path, relocated, destinations, stage):
    raw = match[1].decode()
    if "://" in raw or ":" in raw or raw.startswith("/"):
        return match[1]
    target = PurePosixPath(posixpath.normpath(str(path.parent / raw)))
    if target.parts[:1] == ("..",) or not (stage / target).exists():
        return match[1]
    mapped = destinations.get(target, target)
    if relocated == path and mapped == target:
        return match[1]
    return posixpath.relpath(mapped, relocated.parent).encode()


def _change(stage, path, pattern, names, destinations):
    candidate = stage / path
    if (
        candidate.resolve() != candidate
        or _HISTORY.intersection(path.parts)
        or (path.suffix not in _TEXT_FILES and path.name != ".gitignore")
    ):
        return None
    ticket = "__TICKETS" in path.parts
    if ticket and path.suffix != ".md":
        return None
    original = candidate.read_bytes()
    updated = original
    if path.suffix == ".md":
        moved = destinations.get(path, path)
        updated = _LINK.sub(
            lambda match: _relative_link(
                match, path, moved, destinations, stage
            ),
            updated,
        )
    if not ticket:
        updated = pattern.sub(
            lambda match: names[match[1].decode()].encode(), updated
        )
    if original == updated:
        return None
    if path.suffix == ".md" and original.startswith(b"---\n"):
        updated = _edit_atom(updated, original, ticket=ticket)
    if updated is not None:
        candidate.write_bytes(updated)
    return updated


def rewrite(stage, matches, names, destinations):
    old_names = b"|".join(
        re.escape(name.encode())
        for name in sorted(names, key=len, reverse=True)
    )
    pattern = re.compile(
        rb"(?<![A-Za-z0-9_])(" + old_names + rb")(?=$|[^A-Za-z0-9_]|__)"
    )
    edited, review = [], []
    references = set(matches)
    for source in (*destinations, *matches):
        if _HISTORY.intersection(source.parts):
            continue
        if source in destinations and source.suffix == ".md":
            references.add(source)
    explicit = set(matches)
    for path in sorted(references):
        if _HISTORY.intersection(path.parts):
            continue
        if _change(stage, path, pattern, names, destinations) is None:
            if path in explicit:
                review.append(path.as_posix())
        else:
            edited.append(path)
    return edited, review
