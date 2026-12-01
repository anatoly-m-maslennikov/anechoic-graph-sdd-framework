"""Apply an in-place Draft edit and move its companion files if needed."""

from ..ATOM_FILE_WRITER.atom_file_writer__pub import FileChange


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
    if source.path != destination:
        old_root = source.path.with_suffix("")
        new_root = destination.with_suffix("")
        for path, native in reader.companion(source.path):
            carrier = reader.read(path) if native else None
            target = new_root / path.relative_to(old_root)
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
