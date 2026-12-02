"""Resolve and account for exact revisions affected by a promotion."""

from ..ATOM_FILE_READER.atom_file_reader__pub import summary_line

from .status_policy import (
    changed_header,
    is_current,
    publishing,
    status,
    version,
)


class Revisions:
    def __init__(self, reader, rejected=None):
        self.reader = reader
        self.entries = {}
        self.reserved = {}
        self.rejected = {} if rejected is None else rejected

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

    def target(self, reference, *, allow_draft=False):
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
            qualified, other = [], []
            for item in self._at_version(ref):
                if version(item) != ref.version:
                    continue
                choices = (
                    qualified
                    if (status(item) == "draft") == ref.draft
                    else other
                )
                choices.append(item)
            # A recorded Draft predecessor may have advanced since revision.
            resolved = _one(
                qualified or (other if ref.draft or allow_draft else []),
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
        return (
            {
                item.ref.version or version(self.reader.read_revision(item))
                for item in self.for_id(atom_id)
                if item.path != carrier.path
            }
            | self.reserved.get(atom_id, set())
            | self.rejected.get(atom_id, set())
        )

    def reserve(self, atom_id, version):
        self.reserved.setdefault(atom_id, set()).add(version)


def predecessors(reader, revisions, source, target):
    atom_id = source.header["atom_id"]
    if target == "ready":
        ready = _one(
            (
                item
                for item in revisions.published(atom_id)
                if status(item) == "ready"
            ),
            f"Ready {atom_id}",
        )
        return [reader.read(ready.path)] if ready else []
    if not publishing(source, target):
        return []
    current = revisions.current(atom_id)
    selected = {current.path: current} if current else {}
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


def promoted_header(reader, source, target, replaced, title):
    if publishing(source, target):
        own_id = source.header["atom_id"]
        baseline = next(
            (
                item
                for item in replaced
                if item.header["atom_id"] == own_id and is_current(item)
            ),
            None,
        )
        if baseline is None:
            baseline = max(
                (
                    item
                    for item in replaced
                    if item.header["atom_id"] == own_id
                ),
                key=version,
                default=None,
            )
        if baseline is not None and summary_line(baseline.content) != title:
            marker = own_id.rsplit("-", 2)[1]
            return changed_header(
                source.header,
                target,
                atom_id=reader.next_id(marker),
                version=1,
            )
    return changed_header(source.header, target)


def archive_destination(writer, revisions, carrier, location, title):
    occupied = revisions.occupied_versions(carrier)
    atom_id = carrier.header["atom_id"]
    initial = version(carrier)
    for candidate in range(initial, initial + 101):
        if candidate in occupied:
            continue
        header = changed_header(carrier.header, "archived", version=candidate)
        destination = writer.destination(header, title, *location)
        if not writer.occupied(destination):
            revisions.reserve(atom_id, candidate)
            return header, destination
    raise FileExistsError(
        f"Archive Version retries exhausted for {atom_id}@{initial}"
    )


def _one(items, name):
    items = list(items)
    if len(items) > 1:
        raise ValueError(f"Ambiguous revision for {name}")
    return items[0] if items else None
