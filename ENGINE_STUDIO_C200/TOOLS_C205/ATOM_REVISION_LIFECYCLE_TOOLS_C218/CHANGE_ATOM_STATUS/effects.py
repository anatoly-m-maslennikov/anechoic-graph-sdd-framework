"""Describe file moves and produce receipts from verified files."""

from pathlib import Path

from pydantic.dataclasses import dataclass

from ..ATOM_FILE_READER.atom_file_reader__shared import Carrier
from ..ATOM_FILE_WRITER.atom_file_writer__shared import FileChange
from .status_policy import exact_reference


@dataclass(frozen=True)
class Effect:
    source: Path
    destination: Path
    original: Carrier | None = None
    header: dict | None = None
    kind: str = "moved"

    def change(self):
        original = self.original
        changed_header = (
            self.header
            if original is not None and self.header != original.header
            else None
        )
        return FileChange(
            self.source,
            self.destination,
            changed_header,
            original.content if original is not None and changed_header is not None else None,
            original.digest if original is not None else None,
        )

    def verify(self, reader):
        result = {
            "kind": self.kind,
            "from_path": self.source.relative_to(reader.root).as_posix(),
            "path": self.destination.relative_to(reader.root).as_posix(),
            "filename": self.destination.name,
        }
        if self.original:
            saved = reader.read(self.destination)
            if (saved.header, saved.content, saved.path) != (
                self.header,
                self.original.content,
                self.destination,
            ):
                raise ValueError(
                    f"Status effect verification failed: {self.destination}"
                )
            result.update(
                {
                    "from_ref": exact_reference(self.original.header),
                    "ref_id": exact_reference(saved.header),
                    "atom_id": saved.header["atom_id"],
                    **saved.header["state"],
                    "header": saved.header,
                    "content": saved.content,
                }
            )
        return result


def carrier_effect(source, destination, header, kind="moved"):
    return Effect(source.path, destination, source, header, kind)
