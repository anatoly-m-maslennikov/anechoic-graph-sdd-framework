"""Create and verify the selected watcher continuity binding."""

import hashlib
import hmac
import json
import os
import secrets
import stat
import threading

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__pub import (
    CEILINGS,
    ReadContext,
    open_regular,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.manifest_pin__pub import (
    check_native_manifest,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    PROJECT_SELECTION,
)


class _ContinuityAuthority:
    """One in-memory witness authority for one live Project coordinator."""

    def __init__(self, selection, history):
        self.scope = (
            selection.instance_id,
            str(selection.root),
            str(selection.control_relative),
            str(history._path),
        )
        self.lock = threading.RLock()
        self.generation = 0
        self.secret = secrets.token_bytes(32)
        self.pending = None
        self.closed = False
        self.blocked = False

    def mac(self, payload):
        content = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hmac.new(
            self.secret, content.encode("utf-8"), "sha256"
        ).hexdigest()

    def check(self, witness):
        if (
            self.closed
            or self.blocked
            or self.pending is None
            or witness != self.pending
            or witness["payload"].get("authority_generation")
            != self.generation
            or not hmac.compare_digest(
                witness["mac"], self.mac(witness["payload"])
            )
        ):
            raise ValueError("Watcher continuity authority is unavailable")

    def close(self):
        with self.lock:
            self.closed = True
            self.pending = None
            self.secret = b""

    def status(self):
        with self.lock:
            if self.closed:
                return {"state": "closed"}
            if self.blocked:
                return {"state": "fenced"}
            return {
                "state": "pending" if self.pending is not None else "ready"
            }


def _verified_structure_digest(path):
    descriptor = open_regular(path)
    digest = hashlib.sha256()
    with os.fdopen(descriptor, "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError("Watcher Structure is unavailable")
        remaining = before.st_size
        while remaining:
            chunk = stream.read(min(remaining, 1024 * 1024))
            if not chunk:
                raise ValueError("Watcher Structure changed during binding")
            digest.update(chunk)
            remaining -= len(chunk)
        after = os.fstat(stream.fileno())
    current = path.lstat()
    if (
        before.st_dev,
        before.st_ino,
        before.st_size,
        before.st_mtime_ns,
        before.st_ctime_ns,
    ) != (
        after.st_dev,
        after.st_ino,
        after.st_size,
        after.st_mtime_ns,
        after.st_ctime_ns,
    ) or (
        after.st_dev,
        after.st_ino,
        after.st_size,
        after.st_mtime_ns,
        after.st_ctime_ns,
    ) != (
        current.st_dev,
        current.st_ino,
        current.st_size,
        current.st_mtime_ns,
        current.st_ctime_ns,
    ):
        raise ValueError("Watcher Structure changed during binding")
    return digest.hexdigest()


def _successor_binding(selection, catalog_generation, model_pin):
    if (
        selection.structure_snapshot is None
        or not isinstance(model_pin, (tuple, list))
        or len(model_pin) != 3
        or not all(isinstance(part, str) and part for part in model_pin)
        or selection.root.resolve() != selection.root
    ):
        raise ValueError("Watcher successor binding is unavailable")
    reader = ReadContext(roots=[str(selection.root)], limits=dict(CEILINGS))
    check_native_manifest(reader, selection, None)
    root = selection.root.stat()
    structure_sha256 = _verified_structure_digest(selection.structure_snapshot)
    normalized = PROJECT_SELECTION.dump_python(selection, mode="json")
    normalized["structure_snapshot"] = None
    encoded = json.dumps(
        normalized,
        sort_keys=True,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).encode("utf-8")
    return {
        "selection_sha256": hashlib.sha256(encoded).hexdigest(),
        "manifest_sha256": selection.manifest_sha256,
        "model_fingerprint": model_pin[1],
        "model_descriptor_sha256": model_pin[2],
        "structure_sha256": structure_sha256,
        "catalog_generation": catalog_generation,
        "root_device": root.st_dev,
        "root_inode": root.st_ino,
    }
