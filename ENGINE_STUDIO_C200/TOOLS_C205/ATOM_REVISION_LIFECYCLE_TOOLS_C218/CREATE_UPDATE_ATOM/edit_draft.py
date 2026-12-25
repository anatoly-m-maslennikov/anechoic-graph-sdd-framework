"""Apply an in-place Draft edit and move its companion files if needed."""

from datetime import datetime

from ..ATOM_FILE_WRITER.atom_file_writer__shared import FileChange


class StaleDraft(ValueError):
    pass


def prepare_edit(fields, body, source, expected_updated_at):
    original = source.header["state"]
    recorded = original.get("updated_at")
    if isinstance(recorded, datetime):
        recorded = recorded.isoformat()
    if expected_updated_at is not None and recorded != expected_updated_at:
        raise StaleDraft("The selected Draft changed after it was read")
    if (
        fields | {"state": original} == source.header
        and body == source.content
    ):
        fields["state"] = original
    else:
        fields["state"] = {
            **original,
            "updated_at": fields["state"]["updated_at"],
        }


def remove_authored_relations(fields, removals):
    if not removals:
        return
    relations = fields.get("relations", {}).copy()
    for item in removals:
        if not isinstance(item, dict) or item.keys() != {"type", "ref_id"}:
            raise ValueError("Remove Relations requires type and ref_id")
        name, target = item["type"], item["ref_id"]
        if not isinstance(name, str) or not isinstance(target, str):
            raise ValueError(
                "Remove Relation requires text type and reference"
            )
        if target in relations.get(name, ()):
            relations[name] = [ref for ref in relations[name] if ref != target]
            if not relations[name]:
                del relations[name]
    if relations:
        fields["relations"] = relations
    elif "relations" in fields:
        del fields["relations"]


def companion_moves(reader, source, destination):
    if source.path == destination:
        return
    old_root = source.path.with_suffix("")
    new_root = destination.with_suffix("")
    for path, native in reader.companion(source.path):
        yield path, new_root / path.relative_to(old_root), native


def edit_draft(reader, writer, source, destination, header, content, verify):
    if (source.path, source.header, source.content) == (
        destination,
        header,
        content,
    ):
        return verify()
    moved = []
    changes = [
        FileChange(source.path, destination, header, content, source.digest)
    ]
    for path, target, native in companion_moves(reader, source, destination):
        carrier = reader.read(path) if native else None
        changes.append(
            FileChange(
                path,
                target,
                source_digest=carrier.digest if native else None,
            )
        )
        if native:
            moved.append((carrier, target))
    with writer.changes(changes):
        receipt = verify()
        for original, target in moved:
            if reader.read(target).digest != original.digest:
                raise ValueError(f"Draft companion readback failed: {target}")
        return receipt
