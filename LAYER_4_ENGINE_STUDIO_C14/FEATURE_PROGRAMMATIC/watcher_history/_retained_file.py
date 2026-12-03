"""Verify exact bytes and identity of the retained watcher history file."""

import hashlib
import json
import os
import stat

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__pub import (
    open_regular,
)

from ._records import validate_change_record


def _read_history_digest(stream, size):
    digest = hashlib.sha256()
    length = 0
    remaining = size
    while remaining:
        chunk = stream.read(min(remaining, 1024 * 1024))
        if not chunk:
            raise ValueError("Watcher history changed during read")
        remaining -= len(chunk)
        digest.update(chunk)
        length += len(chunk)
    return length, digest


def _read_history_rows(stream, size):
    stream.seek(0)
    rows = []
    remaining = size
    while remaining:
        line = stream.readline(remaining)
        if not line:
            raise ValueError("Watcher history changed during read")
        remaining -= len(line)
        if line.rstrip(b"\r\n"):
            rows.append(
                validate_change_record(json.loads(line.decode("utf-8")))
            )
    return rows


def _file_version(info):
    return (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )


def _read_verified_history(descriptor, expected_state):
    with os.fdopen(descriptor, "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("Watcher history is not a regular file")
        if expected_state is not None and (
            not expected_state["present"]
            or before.st_size != expected_state["length"]
        ):
            raise ValueError("Watcher history size or presence changed")
        length, digest = _read_history_digest(stream, before.st_size)
        if (
            expected_state is not None
            and digest.hexdigest() != expected_state["sha256"]
        ):
            raise ValueError("Watcher history content changed")
        rows = _read_history_rows(stream, before.st_size)
        after = os.fstat(stream.fileno())
    return before, after, length, digest, rows


def _verified_history_file(history, *, expected_state=None):
    """Read and validate one exact canonical file state for handoff."""
    if history._path.resolve() != history._path:
        raise ValueError("Watcher history path differs from its Project")
    try:
        descriptor = open_regular(history._path)
    except FileNotFoundError:
        state = {"present": False, "length": 0, "sha256": None}
        if expected_state is not None and state != expected_state:
            raise ValueError("Watcher history presence changed")
        return state, [], hashlib.sha256()
    try:
        before, after, length, digest, rows = _read_verified_history(
            descriptor, expected_state
        )
        current = history._path.lstat()
        if (
            length != before.st_size
            or _file_version(before) != _file_version(after)
            or _file_version(after) != _file_version(current)
        ):
            raise ValueError("Watcher history changed during read")
    except (UnicodeError, json.JSONDecodeError) as error:
        raise ValueError("Watcher history unavailable") from error
    state = {"present": True, "length": length, "sha256": digest.hexdigest()}
    if expected_state is not None and state != expected_state:
        raise ValueError("Watcher history content changed")
    return state, rows, digest


def _written_history_state(rows, *, prefix=None, prefix_length=0):
    digest = prefix.copy() if prefix is not None else hashlib.sha256()
    length = prefix_length
    for row in rows:
        raw = (
            json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n"
        ).encode("utf-8")
        digest.update(raw)
        length += len(raw)
    return {"present": True, "length": length, "sha256": digest.hexdigest()}
