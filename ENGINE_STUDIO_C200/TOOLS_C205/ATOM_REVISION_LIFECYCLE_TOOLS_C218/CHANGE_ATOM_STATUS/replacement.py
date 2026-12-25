"""Resolve and account for exact revisions affected by a promotion."""

from ..ATOM_FILE_READER.atom_file_reader__shared import summary_line
from .status_policy import (
    changed_header,
    is_current,
    status,
    version,
)


class Revisions:
    def __init__(self, reader):
        self.reader = reader
        self.entries = {}
        self.reserved = {}

    def for_id(self, atom_id):
        if atom_id not in self.entries:
            self.entries[atom_id] = list(self.reader.revision_names(atom_id))
        return self.entries[atom_id]

    def published(self, atom_id):
        return (
            self.reader.read_revision(name)
            for name in self.for_id(atom_id)
            if name.ref.version is None
        )

    def current(self, atom_id):
        return _one(
            (item for item in self.published(atom_id) if is_current(item)),
            atom_id,
        )

    def target(self, reference):
        ref = self.reader.reference(reference)
        if ref.version is None:
            current = self.current(ref.atom_id)
            if current is not None:
                return current
            if any(
                item.ref.version is not None and not item.ref.draft
                for item in self.for_id(ref.atom_id)
            ):
                return None
        else:
            resolved = _one(
                (
                    item
                    for item in self._at_version(ref)
                    if version(item) == ref.version
                ),
                reference,
            )
            if resolved is not None:
                return resolved
        raise ValueError(f"Missing replacement target: {reference}")

    def _at_version(self, reference):
        return (
            self.reader.read_revision(name)
            for name in self.for_id(reference.atom_id)
            if name.ref.version is None
            or name.ref.version == reference.version
        )

    def occupied_versions(self, carrier):
        atom_id = carrier.header["atom_id"]
        return {
            item.ref.version or version(self.reader.read_revision(item))
            for item in self.for_id(atom_id)
            if item.path != carrier.path
        } | self.reserved.get(atom_id, set())

    def reserve(self, atom_id, version):
        self.reserved.setdefault(atom_id, set()).add(version)

    def require_consistent_summary(self, source, title):
        atom_id = source.header["atom_id"]
        for name in self.for_id(atom_id):
            if name.path == source.path:
                continue
            revision = self.reader.read(name.path)
            existing = summary_line(revision.content, required=False)
            if existing is not None and existing != title:
                raise ValueError(f"Conflicting Summaries for Atom {atom_id}")


def predecessors(reader, revisions, source):
    atom_id = source.header["atom_id"]
    selected = {
        name.path: revision
        for name in revisions.for_id(atom_id)
        if name.path != source.path
        if status(revision := reader.read_revision(name)) != "archived"
    }
    references = source.header.get("relations", {}).get(
        "IS_REPLACEMENT_FOR", []
    )
    if not isinstance(references, list):
        raise ValueError("IS_REPLACEMENT_FOR must be a list of references")
    for reference in references:
        predecessor = revisions.target(reference)
        if predecessor is not None and status(predecessor) != "archived":
            if predecessor.path == source.path:
                raise ValueError("A revision cannot replace itself")
            selected[predecessor.path] = predecessor
    return [reader.read(item.path) for item in selected.values()]


def archive_destination(writer, revisions, carrier, location, title):
    atom_id = carrier.header["atom_id"]
    current_version = version(carrier)
    if current_version in revisions.occupied_versions(carrier):
        raise FileExistsError(
            f"Occupied lifecycle revision: {atom_id}@{current_version}"
        )
    header = changed_header(carrier.header, "archived")
    destination = writer.destination(header, title, *location)
    revisions.reserve(atom_id, current_version)
    return header, destination


def _one(items, name):
    items = list(items)
    if len(items) > 1:
        raise ValueError(f"Ambiguous revision for {name}")
    return items[0] if items else None
