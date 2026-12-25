"""Map the legacy Ticket Status vocabulary once in one Project."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from ..ATOM_FILE_READER.atom_file_reader__shared import AtomFileReader
from ..ATOM_FILE_WRITER.atom_file_writer__shared import (
    AtomFileWriter,
    FileChange,
    renamed_status_bytes,
)


def migrate_ticket_statuses(reader, writer, *, apply=False):
    with writer.guard():
        changes, renamed = _plan(reader, writer.control_root / "__TICKETS")
        if apply and changes:
            with writer.changes(changes):
                _verify(reader, changes)
    return {
        "backlog_to_in_queue": renamed["backlog"],
        "in_queue_to_active": renamed["in_queue"],
        "files": len(changes),
        "applied": bool(apply and changes),
    }


def _plan(reader, control):
    counts = {"backlog": 0, "in_queue": 0}
    directories = {}
    changes = {}
    paths = sorted(
        reader.ticket_paths(control), key=lambda p: (len(p.parts), p)
    )
    for path in paths:
        header = reader.read(path, header_only=True).header
        if header.get("atom_family") != "TKT":
            raise ValueError(f"Ticket family disagrees with filename: {path}")
        old = header["state"]["status"]
        new = _renamed_status(path, old)
        if new is None:
            continue
        destination = _remap(path, directories)
        if old == "backlog":
            destination = (
                destination.parent.with_name("in_queue") / destination.name
            )
            directories[path.with_suffix("")] = destination.with_suffix("")
        _, raw = reader.read_bytes(path)
        changes[path] = FileChange(
            path,
            destination,
            source_digest=sha256(raw).hexdigest(),
            raw=renamed_status_bytes(raw, old, new),
        )
        counts[old] += 1
    for source in directories:
        for path, native in reader.companion(
            source.with_name(source.name + ".md")
        ):
            if path not in changes:
                digest = reader.read(path).digest if native else None
                changes[path] = FileChange(
                    path, _remap(path, directories), source_digest=digest
                )
    return list(changes.values()), counts


def _renamed_status(path, status):
    if status == "backlog":
        if path.parent.name != "backlog":
            raise ValueError(
                f"Legacy Backlog carrier is outside its Status folder: {path}"
            )
        return "in_queue"
    if status == "in_queue" and path.parent.name != "in_queue":
        return "active"
    return None


def _remap(path, directories):
    parent = next((item for item in path.parents if item in directories), None)
    return directories[parent] / path.relative_to(parent) if parent else path


def _verify(reader, changes):
    for change in changes:
        if change.raw is not None or change.source_digest is not None:
            _, saved = reader.read_bytes(change.destination)
            expected = (
                change.source_digest
                if change.raw is None
                else sha256(change.raw).hexdigest()
            )
            if sha256(saved).hexdigest() != expected:
                raise ValueError(
                    f"Ticket Status migration readback failed: {change.destination}"
                )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--control-root", type=Path, required=True)
    parser.add_argument("--prefix", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    result = migrate_ticket_statuses(
        AtomFileReader(args.root, args.prefix),
        AtomFileWriter(args.root, args.control_root),
        apply=args.apply,
    )
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
