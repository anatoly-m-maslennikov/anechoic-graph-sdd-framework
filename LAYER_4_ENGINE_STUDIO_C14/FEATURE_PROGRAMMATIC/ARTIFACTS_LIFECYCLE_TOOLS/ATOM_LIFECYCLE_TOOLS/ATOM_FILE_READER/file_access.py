"""Read a bounded regular file through the Project directory."""

import os
from pathlib import Path
import stat


_HEADER_LIMIT = 1024 * 1024
_CARRIER_LIMIT = 32 * 1024 * 1024


def read_project_bytes(root, path, *, header_only=False):
    path = root / Path(path)
    relative = path.relative_to(root)
    if not relative.parts or ".." in relative.parts:
        raise ValueError(f"Carrier must be a Project file: {path}")
    with os.fdopen(_open_file(root, relative), "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError(f"Carrier is not a regular file: {path}")
        if header_only:
            raw = _read_header(stream, path)
        else:
            raw = stream.read(_CARRIER_LIMIT + 1)
            if len(raw) > _CARRIER_LIMIT:
                raise ValueError(f"Carrier exceeds read limit: {path}")
    return path, raw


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
