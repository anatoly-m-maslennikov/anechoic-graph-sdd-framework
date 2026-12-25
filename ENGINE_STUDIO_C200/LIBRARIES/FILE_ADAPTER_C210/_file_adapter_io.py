"""Path and descriptor primitives used by the bounded File Adapter."""

import os
from pathlib import Path


class ReadFailure(OSError):
    pass


class LimitReached(RuntimeError):
    def __init__(self, limit: str) -> None:
        super().__init__(limit)
        self.limit = limit


def protected(path: Path) -> bool:
    return any(
        part == ".env"
        or part.startswith(".env.")
        or part.endswith(".env")
        or part in {".ssh", ".aws", ".gnupg"}
        for part in path.parts
    )


def open_regular(path: Path, *, directory: bool = False) -> int:
    """Open every path component with O_NOFOLLOW to close \
symlink TOCTOU gaps."""
    descriptor = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parts[1:-1]:
            child = os.open(
                part,
                os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                dir_fd=descriptor,
            )
            os.close(descriptor)
            descriptor = child
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        return os.open(
            path.name,
            flags | (os.O_DIRECTORY if directory else 0),
            dir_fd=descriptor,
        )
    finally:
        os.close(descriptor)
