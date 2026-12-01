"""Capture the admitted C30 inventory through the Rust process."""

import base64
from contextlib import contextmanager
from datetime import date, datetime
from itertools import batched
import json
import os
import shutil
import subprocess

from ...ADAPTERS_C30__pub import LimitReached, ReadFailure
from ...carriers.content.carrier_read__pub import CarrierError


_ERRORS = {
    "CARRIER_UNSUPPORTED": (
        "CARRIER_UNSUPPORTED",
        "Atom validation supports YAML frontmatter.",
    ),
    "YAML_ALIAS": (
        "YAML_UNSUPPORTED",
        "YAML aliases require an unsupported adapter.",
    ),
    "YAML_MERGE": ("YAML_UNSUPPORTED", "YAML merge keys are unsupported."),
    "YAML_LIMIT": (
        "YAML_UNSUPPORTED",
        "YAML exceeds the parser safety ceiling.",
    ),
    "YAML_MAPPING_KEY": (
        "YAML_INVALID",
        "Frontmatter mapping keys must be strings.",
    ),
    "YAML_NOT_MAPPING": (
        "YAML_INVALID",
        "Frontmatter must contain one mapping.",
    ),
    "YAML_DUPLICATE_KEY": (
        "YAML_DUPLICATE_KEY",
        "Duplicate frontmatter mapping key.",
    ),
}


def _metadata(value):
    if isinstance(value, list):
        return [_metadata(item) for item in value]
    if not isinstance(value, dict):
        return value
    ((tag, value),) = value.items()
    if tag == "mapping":
        return {key: _metadata(item) for key, item in value.items()}
    if tag == "pairs":
        return [(_metadata(key), _metadata(item)) for key, item in value]
    return {
        "binary": base64.b64decode,
        "date": date.fromisoformat,
        "datetime": datetime.fromisoformat,
        "float": float,
        "integer": int,
        "set": set,
    }[tag](value)


def record_rust_read(row, reader, path, relative, hashes):
    """Account for Rust's exact read in the existing currentness guard."""
    if row["file_version"] is None:
        hashes.pop(relative, None)
        error = row["error"]
        if error in ("max_file_bytes", "max_total_read_bytes"):
            raise LimitReached(error)
        if error == "source_changed":
            raise ReadFailure("Input changed during read.")
        if row["errno"] is not None:
            raise OSError(row["errno"], os.strerror(row["errno"]), str(path))
        reader.allowed(path)
        raise ReadFailure("Input is not a regular file.")
    device, inode, size, modified, mtime_ns, changed, ctime_ns = map(
        int, row["file_version"].split(":")
    )
    reader.checkpoint()
    reader.check_size(size)
    reader.bytes_read += size
    reader.versions[str(path)] = (
        device,
        inode,
        size,
        modified * 1_000_000_000 + mtime_ns,
        changed * 1_000_000_000 + ctime_ns,
    )
    reader.metadata_inputs.add(str(path))
    hashes[relative] = row["source_sha256"]


def rust_syntax(row, reader, path, relative, hashes):
    record_rust_read(row, reader, path, relative, hashes)
    if row["error"]:
        raise CarrierError(
            *_ERRORS.get(
                row["error"],
                (
                    "CARRIER_INVALID",
                    "Unreadable UTF-8 or malformed frontmatter.",
                ),
            )
        )
    return (
        _metadata(row["metadata"]),
        row["body"].encode("utf-8"),
        row["source_bytes"],
        row["source_lines"],
    )


class RustCapture:
    def __init__(self, process, root):
        self.process = process
        self.root = root
        handshake = self._reply()
        self.batch_rows = handshake.get("batch_rows")
        if (
            handshake.get("protocol") != 1
            or type(self.batch_rows) is not int
            or self.batch_rows < 1
        ):
            raise RuntimeError("Incompatible Rust Atom capture protocol")

    def _reply(self):
        raw = self.process.stdout.readline()
        if not raw:
            raise RuntimeError("Rust Atom capture stopped before publication")
        return json.loads(raw)

    def rows(self, paths, reader, *, parse=True):
        for batch in batched(paths, self.batch_rows):
            request = {
                "paths": [
                    path.relative_to(self.root).as_posix() for path in batch
                ],
                "file_limit": reader.limits["max_file_bytes"],
                "remaining": reader.limits["max_total_read_bytes"]
                - reader.bytes_read,
                "parse": parse,
            }
            self.process.stdin.write(json.dumps(request).encode() + b"\n")
            self.process.stdin.flush()
            for path, relative in zip(batch, request["paths"], strict=True):
                row = self._reply()
                if row.get("path") != relative:
                    raise RuntimeError(
                        "Rust Atom capture returned an unexpected path"
                    )
                yield path, row
            if self._reply() != {"complete": True}:
                raise RuntimeError(
                    "Rust Atom capture did not complete the batch"
                )


@contextmanager
def open_rust_capture(root):
    configured = os.environ.get("ANECHOIC_ATOM_INGEST")
    executable = (
        None
        if configured == "python"
        else shutil.which(configured or "anechoic-atom-ingest")
    )
    if not executable:
        if configured and configured != "python":
            raise RuntimeError("Configured Rust Atom Loader is unavailable")
        yield None
        return
    with subprocess.Popen(
        [executable, "--studio-capture", str(root)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as process:
        try:
            yield RustCapture(process, root)
        except BaseException:
            process.kill()
            raise
        finally:
            process.stdin.close()
        if process.wait() != 0:
            raise RuntimeError("Rust Atom capture process failed")
