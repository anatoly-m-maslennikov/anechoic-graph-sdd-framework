"""Read exact native Atom revisions and allocate from carrier filenames."""

from hashlib import sha256
from pathlib import Path
import os
import re

from pydantic.dataclasses import dataclass

from .carrier_identity import checked_identity as _identity
from .carrier_summary import summary_heading_end as summary_heading_end
from .carrier_summary import summary_line as summary_line
from .companion_inventory import (
    companion_files,
    enclosing_carrier as enclosing_carrier,
)
from .carrier_yaml import parse_carrier
from .file_access import read_project_bytes


@dataclass(frozen=True)
class AtomReference:
    atom_id: str
    version: int | None
    draft: bool


@dataclass(frozen=True)
class CarrierName:
    path: Path
    ref: AtomReference


@dataclass(frozen=True)
class Carrier:
    header: dict
    content: str
    path: Path
    digest: str


FAMILY_MARKERS = {"SPEC": "S", "TKT": "T"}
_IGNORED = {
    ".anechoic_archive",
    ".anechoic_install",
    ".anechoic_legacy",
    ".anechoic_runtime",
    ".anechoic_tmp",
    "_anechoic_legacy",
    ".git",
    ".venv",
    "000_ANECHOIC_framework",
    "__pycache__",
    "node_modules",
}


class AtomFileReader:
    def __init__(self, root, prefix, *, control_root=None):
        self.root = Path(root).resolve(strict=True)
        self.control_root = (
            self.root
            if control_root is None
            else (self.root / control_root).resolve(strict=True)
        )
        if not self.control_root.is_relative_to(self.root):
            raise ValueError("Atom inventory must be inside the Project")
        self.prefix = prefix
        identifier = rf"{re.escape(prefix)}-[ST]-[0-9]+"
        reference = rf"({identifier})(?:@([1-9][0-9]*)(-draft)?)?"
        self._ref = re.compile(reference)
        self._file = re.compile(reference + r"-.+--.+\.md")

    def reference(self, text):
        match = self._ref.fullmatch(text)
        if match is None:
            raise ValueError(f"Invalid Atom reference: {text!r}")
        return _reference(match)

    def _matching_names(self, prefix):
        directories = [self.control_root]
        if self.control_root != self.root:
            yield from self._root_names(prefix)
        while directories:
            with os.scandir(directories.pop()) as entries:
                for entry in entries:
                    name = entry.name
                    if entry.is_dir(follow_symlinks=False):
                        if not _ignored(name):
                            directories.append(entry.path)
                    elif name.startswith(prefix):
                        match = self._file.fullmatch(name)
                        if match and entry.is_file(follow_symlinks=False):
                            yield entry.path, match

    def _root_names(self, prefix):
        with os.scandir(self.root) as entries:
            for entry in entries:
                if entry.name.startswith(prefix) and entry.is_file(
                    follow_symlinks=False
                ):
                    match = self._file.fullmatch(entry.name)
                    if match:
                        yield entry.path, match

    def next_id(self, marker):
        greatest = max(
            (
                int(match[1].rsplit("-", 1)[1])
                for _, match in self._matching_names(
                    f"{self.prefix}-{marker}-"
                )
            ),
            default=0,
        )
        return f"{self.prefix}-{marker}-{greatest + 1}"

    def read(self, path, *, header_only=False):
        path, raw = self.read_bytes(path, header_only=header_only)
        header, content = parse_carrier(raw, path)
        return Carrier(header, content, path, sha256(raw).hexdigest())

    def read_bytes(self, path, *, header_only=False):
        return read_project_bytes(self.root, path, header_only=header_only)

    def matches_digest(self, path, expected):
        try:
            _, raw = self.read_bytes(path)
        except (OSError, ValueError):
            return False
        return sha256(raw).hexdigest() == expected

    def ticket_paths(self, control_root):
        for path, match in self._matching_names(f"{self.prefix}-T-"):
            if match[2] is None and Path(path).is_relative_to(control_root):
                yield Path(path)

    def revision_names(self, atom_id):
        return (
            CarrierName(Path(path), _reference(match))
            for path, match in self._matching_names(atom_id)
            if match[1] == atom_id
        )

    def active_declaration_paths(self, atom_ids):
        for path, match in self._matching_names(f"{self.prefix}-S-"):
            if match[1] in atom_ids and match[2] is None:
                yield match[1], Path(path)

    def read_revision(self, name):
        carrier = self.read(name.path, header_only=True)
        _identity(carrier.header, name)
        return carrier

    def companion(self, carrier_path):
        return companion_files(Path(carrier_path).with_suffix(""), self._file)

    def select(
        self,
        ref,
        *,
        projected_path=None,
        allocate=False,
        owner=False,
        allow_draft_owner=False,
    ):
        projected = self._projected_source(ref, projected_path, owner)
        names = self.revision_names(ref.atom_id)
        greatest = 0
        matches = []
        draft_owners = []
        can_use_draft = (
            owner
            and allow_draft_owner
            and ref.version is None
            and "-T-" in ref.atom_id
        )
        for item in names:
            version = item.ref.version
            if version is not None and item.ref != ref:
                greatest = max(greatest, version)
                if can_use_draft and item.ref.draft:
                    draft_owners.append(item)
                continue
            if ref.draft and version is None and not allocate:
                continue
            header = self.read(item.path, header_only=True).header
            actual_version, status = _identity(header, item)
            greatest = max(greatest, actual_version)
            if _matches(ref, actual_version, status, owner):
                matches.append(item)
        if not matches and draft_owners:
            matches = draft_owners
            ref = draft_owners[0].ref
        if len(matches) != 1:
            raise ValueError(
                f"Expected one carrier for {ref.atom_id}, found {len(matches)}"
            )
        item = matches[0]
        source = (
            projected
            if projected and projected.path == item.path
            else self.read(item.path)
        )
        version, status = _identity(source.header, item)
        if not _matches(ref, version, status, owner) or (
            allocate and version > greatest
        ):
            raise ValueError(f"Selected carrier changed: {source.path}")
        return source, greatest + 1

    def _projected_source(self, ref, path, owner):
        if path is None:
            return None
        path = self.root / path
        if not path.is_relative_to(self.root) or any(
            _ignored(part) or part == ".."
            for part in path.relative_to(self.root).parts
        ):
            return None
        match = self._file.fullmatch(path.name)
        if not match or match[1] != ref.atom_id:
            return None
        try:
            source = self.read(path)
        except FileNotFoundError:
            return None
        version, status = _identity(
            source.header, CarrierName(path, _reference(match))
        )
        return source if _matches(ref, version, status, owner) else None


def _reference(match):
    return AtomReference(
        match[1], int(match[2]) if match[2] else None, bool(match[3])
    )


def _ignored(name):
    return name in _IGNORED or name.endswith("__tests")


def _matches(reference, version, status, owner):
    if reference.version is None:
        if owner and "-T-" in reference.atom_id:
            return status not in {"draft", "archived"}
        return status == "active"
    return reference.version == version and (
        (status == "draft") == reference.draft
    )
