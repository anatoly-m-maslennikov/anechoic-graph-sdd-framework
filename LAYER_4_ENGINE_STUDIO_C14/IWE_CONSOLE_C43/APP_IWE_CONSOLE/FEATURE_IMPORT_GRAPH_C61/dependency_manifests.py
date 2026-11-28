"""Read small dependency declarations without running build tools."""

import os
import stat
import tomllib
from functools import lru_cache
from pathlib import PurePosixPath

_MAX_MANIFEST_BYTES = 256 * 1024


def _signature(info):
    return (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )


@lru_cache(maxsize=32)
def read_manifest(path, signature):
    try:
        flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
        with os.fdopen(os.open(path, flags), "rb") as handle:
            before = os.fstat(handle.fileno())
            if (
                not stat.S_ISREG(before.st_mode)
                or _signature(before) != signature
            ):
                return None
            data = handle.read(_MAX_MANIFEST_BYTES + 1)
            if _signature(os.fstat(handle.fileno())) != signature:
                return None
        return data.decode() if len(data) <= _MAX_MANIFEST_BYTES else None
    except (OSError, UnicodeError):
        return None


def enclosing(root, file, name):
    for folder in file.parents:
        candidate = root / folder / name
        try:
            if candidate.resolve(strict=True) != candidate:
                continue
            info = candidate.stat()
        except (OSError, RuntimeError):
            continue
        if stat.S_ISREG(info.st_mode):
            return folder, read_manifest(candidate, _signature(info))
    return None, None


def cargo_manifest(root, path):
    folder, data = enclosing(root, path, "Cargo.toml")
    if data is None:
        return folder, {}
    try:
        return folder, tomllib.loads(data)
    except (ValueError, TypeError):
        return folder, {}


def go_manifest(root, path):
    folder, text = enclosing(root, path, "go.mod")
    module = None
    dependencies = set()
    if text is None:
        return folder, module, dependencies
    group = False
    replacements = False
    for line in text.splitlines():
        words = line.split("//", 1)[0].split()
        if not words:
            continue
        if words[0] == "module" and len(words) == 2:
            module = words[1].strip('"')
        elif words[0] in {"replace", "exclude"}:
            replacements = True
        elif words == ["require", "("]:
            group = True
        elif words == [")"]:
            group = False
        elif words[0] == "require" and len(words) == 3:
            dependencies.add(words[1].strip('"'))
        elif group and len(words) == 2:
            dependencies.add(words[0].strip('"'))
    return folder, module, dependencies if not replacements else set()


def relative(base, target):
    """Normalize a relative reference while keeping it within the Project."""
    path = PurePosixPath(target)
    if path.is_absolute() or "\\" in target or not target:
        return None
    parts = list(base.parts)
    for part in path.parts:
        if part == "..":
            if not parts:
                return None
            parts.pop()
        else:
            parts.append(part)
    return PurePosixPath(*parts)
