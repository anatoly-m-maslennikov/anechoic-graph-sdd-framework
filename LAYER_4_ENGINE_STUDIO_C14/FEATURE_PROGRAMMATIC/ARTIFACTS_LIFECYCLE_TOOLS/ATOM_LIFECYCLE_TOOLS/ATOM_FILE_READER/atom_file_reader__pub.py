"""Read exact native Atom revisions and allocate from carrier filenames."""

from collections import namedtuple
from hashlib import sha256
from pathlib import Path
import os
import re
import stat

from .carrier_identity import checked_identity as _identity
from .carrier_summary import summary_heading_end as summary_heading_end
from .carrier_summary import summary_line as summary_line
from .companion_inventory import (
    companion_files,
    enclosing_carrier as enclosing_carrier,
)
from .carrier_yaml import parse_carrier


FAMILY_MARKERS = {"SPEC": "S", "TKT": "T"}
AtomReference = namedtuple("AtomReference", "atom_id version draft")
CarrierName = namedtuple("CarrierName", "path ref")
Carrier = namedtuple("Carrier", "header content path digest")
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
_HEADER_LIMIT = 1024 * 1024
_CARRIER_LIMIT = 32 * 1024 * 1024


class AtomFileReader:
    def __init__(self, root, prefix):
        self.root = Path(root).resolve(strict=True)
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
        directories = [self.root]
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
        path = Path(path)
        if not path.is_absolute():
            path = self.root / path
        relative = path.relative_to(self.root)
        if not relative.parts or ".." in relative.parts:
            raise ValueError(f"Carrier must be a Project file: {path}")
        with os.fdopen(_open_file(self.root, relative), "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise ValueError(f"Carrier is not a regular file: {path}")
            if header_only:
                raw = _read_header(stream, path)
            else:
                raw = stream.read(_CARRIER_LIMIT + 1)
                if len(raw) > _CARRIER_LIMIT:
                    raise ValueError(f"Carrier exceeds read limit: {path}")
        header, content = parse_carrier(raw, path)
        return Carrier(header, content, path, sha256(raw).hexdigest())

    def revision_names(self, atom_id):
        return (
            CarrierName(Path(path), _reference(match))
            for path, match in self._matching_names(atom_id)
            if match[1] == atom_id
        )

    def read_revision(self, name):
        carrier = self.read(name.path, header_only=True)
        _identity(carrier.header, name)
        return carrier

    def companion(self, carrier_path):
        return companion_files(Path(carrier_path).with_suffix(""), self._file)

    def select(self, ref, *, projected_path=None, allocate=False, owner=False):
        projected = self._projected_source(ref, projected_path, owner)
        names = self.revision_names(ref.atom_id)
        greatest = 0
        matches = []
        for item in names:
            version = item.ref.version
            if version is not None and item.ref != ref:
                greatest = max(greatest, version)
                continue
            if ref.draft and version is None and not allocate:
                continue
            header = self.read(item.path, header_only=True).header
            actual_version, status = _identity(header, item)
            greatest = max(greatest, actual_version)
            if _matches(ref, actual_version, status, owner):
                matches.append(item)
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


def _open_file(root, relative):
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(root, directory_flags)
    try:
        for part in relative.parts[:-1]:
            child = os.open(part, directory_flags, dir_fd=fd)
            os.close(fd)
            fd = child
        return os.open(
            relative.name,
            os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW,
            dir_fd=fd,
        )
    finally:
        os.close(fd)


def _read_header(stream, path):
    lines = [stream.readline(_HEADER_LIMIT)]
    if lines[0].rstrip(b"\r\n") != b"---":
        raise ValueError(f"Carrier requires YAML frontmatter: {path}")
    remaining = _HEADER_LIMIT - len(lines[0])
    while remaining > 0:
        line = stream.readline(remaining)
        if not line:
            break
        lines.append(line)
        if line in (b"---\n", b"---\r\n"):
            return b"".join(lines)
        remaining -= len(line)
    raise ValueError(f"Missing or oversized carrier Header: {path}")


def _matches(reference, version, status, owner):
    if reference.version is None:
        if owner and "-T-" in reference.atom_id:
            return status not in {"draft", "archived"}
        return status == "active"
    return reference.version == version and (
        (status == "draft") == reference.draft
    )
