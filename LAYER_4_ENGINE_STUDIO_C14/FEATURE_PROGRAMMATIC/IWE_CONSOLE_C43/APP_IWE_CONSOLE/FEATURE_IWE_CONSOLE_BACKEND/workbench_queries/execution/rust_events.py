"""Relay one admitted Project's Rust event source to C45."""

from contextlib import suppress
import json
import logging
import os
from pathlib import Path, PurePosixPath
import selectors
import shutil
import subprocess
import sys
import threading
from time import time_ns

from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    excluded_source_path,
)

_LOG = logging.getLogger(__name__)
_MAX_LINE = 8 * 1024 * 1024
_POLL = 0.1


class _DispatchFailed(OSError):
    """A source event failed and must not be submitted again."""


def _mark_watcher(mode, pid):
    if os.environ.get("ANECHOIC_STARTUP_TIMING") != "1" or sys.stderr is None:
        return
    record = json.dumps(
        {
            "phase": "atom_watcher_ready",
            "loader": "rust",
            "mode": mode,
            "pid": pid,
            "timestamp_ns": time_ns(),
        },
        separators=(",", ":"),
    )
    with suppress(OSError, ValueError):
        print("ANECHOIC_STARTUP_TIMING " + record, file=sys.stderr, flush=True)


def _paths(change, control, extra=None):
    if not isinstance(change, dict) or not isinstance(
        change.get("paths"), list
    ):
        raise ValueError("Invalid Rust event")
    paths = change["paths"]
    if len(paths) > 16:
        raise ValueError("Too many Rust event paths")
    for raw_path in paths:
        if not isinstance(raw_path, str):
            raise ValueError("Invalid Rust event path")
        path = PurePosixPath(raw_path)
        private = any(
            part in (".ssh", ".aws", ".gnupg", ".env")
            or part.startswith(".env.")
            or part.endswith(".env")
            for part in path.parts
        )
        if (
            path.is_absolute()
            or ".." in path.parts
            or path.as_posix() != raw_path
            or private
            or path.is_relative_to(control / "000_ANECHOIC_framework")
            or (
                not path.is_relative_to(control)
                and path != extra
                and excluded_source_path(raw_path, directory=True)
            )
        ):
            raise ValueError("Rust event escaped its Project")
    return paths


def _decode(raw, root, control, extra=None):
    value = json.loads(raw)
    if (
        not isinstance(value, dict)
        or value.get("project") != str(root)
        or type(value.get("reconcile")) is not bool
        or not isinstance(value.get("changes"), list)
        or len(value["changes"]) > 64
        or value.get("watch_backend") not in ("native", "poll")
        or type(value.get("coverage")) is not bool
    ):
        raise ValueError("Invalid Rust event batch")
    changes = []
    reconcile = value["reconcile"]
    lost = value.get("coverage_lost", reconcile)
    if type(lost) is not bool:
        raise ValueError("Invalid Rust coverage state")
    lost |= not value["coverage"]
    for change in value["changes"]:
        paths = _paths(change, control, extra)
        kind = change.get("kind")
        old = new = None
        if kind == "rename_both" and len(paths) == 2:
            old, new = paths
            operation = (
                "rename"
                if PurePosixPath(old).parent == PurePosixPath(new).parent
                else "move"
            )
        elif kind in ("create", "modify", "rename_to") and len(paths) == 1:
            operation = "update" if kind == "modify" else "create"
            new = paths[0]
            reconcile |= kind == "rename_to"
            lost |= kind == "rename_to"
        elif kind in ("remove", "rename_from") and len(paths) == 1:
            operation, old = "remove", paths[0]
            reconcile |= kind == "rename_from"
            lost |= kind == "rename_from"
        else:
            reconcile = True
            lost = True
            continue
        changes.append(
            {"operation": operation, "old_path": old, "new_path": new}
        )
    lost |= reconcile and not changes
    return changes, reconcile, value["watch_backend"], value["coverage"], lost


class RustEvents:
    def __init__(self, selection):
        configured = os.environ.get("ANECHOIC_ATOM_INGEST")
        watcher = os.environ.get("ANECHOIC_ATOM_WATCHER")
        self.executable = shutil.which(
            watcher
            or (configured if configured != "python" else None)
            or "anechoic-atom-ingest"
        )
        if self.executable is None:
            raise RuntimeError("Rust Atom event source is unavailable")
        self.root = selection.root
        self.control = PurePosixPath(selection.control_relative)
        snapshot = selection.structure_snapshot
        self.extra = snapshot if isinstance(snapshot, Path) else None
        self.process = None
        self._start()

    def _start(self):
        environment = {
            name: os.environ[name]
            for name in (
                "PATH",
                "ANECHOIC_RUNTIME_NAMESPACE",
                "LD_LIBRARY_PATH",
                "DYLD_LIBRARY_PATH",
            )
            if name in os.environ
        }
        self.process = subprocess.Popen(
            [
                self.executable,
                "--event-source",
                str(self.root),
                str(self.control),
                "--startup-fence",
                *([str(self.extra)] if self.extra is not None else []),
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            env=environment,
            close_fds=True,
        )

    def close(self):
        process = self.process
        self.process = None
        if process is None:
            return
        if process.poll() is None:
            try:
                process.terminate()
            except ProcessLookupError:
                pass
        process.wait()
        with suppress(OSError, ValueError):
            process.stdin.close()
        process.stdout.close()

    def relay(self, client, stopped, send):
        while client.available and not stopped.is_set():
            try:
                process = self.process
                if process is None:
                    raise OSError("Rust event source is unavailable")
                process.stdin.write(b"\n")
                process.stdin.flush()
                self._read(client, stopped, send)
            except _DispatchFailed as error:
                _LOG.warning(
                    "Rust event dispatch failed: %s; owner_pid=%s stopping=%s",
                    error,
                    os.getpid(),
                    stopped.is_set(),
                )
                return
            except (OSError, ValueError, json.JSONDecodeError) as error:
                _LOG.warning("Rust event source lost coverage: %s", error)
            finally:
                self.close()
            if stopped.wait(_POLL) or not client.available:
                break
            try:
                self._start()
            except OSError as error:
                _LOG.warning("Rust event source restart failed: %s", error)
                continue

    def _read(self, client, stopped, send):
        process = self.process
        if process is None:
            raise OSError("Rust event source is unavailable")
        buffer, covered = bytearray(), False
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout, selectors.EVENT_READ)
            while client.available and not stopped.is_set():
                if not selector.select(_POLL):
                    continue
                chunk = os.read(process.stdout.fileno(), 65536)
                if not chunk:
                    raise OSError("Rust event source exited")
                buffer.extend(chunk)
                while b"\n" in buffer:
                    line, _, rest = buffer.partition(b"\n")
                    buffer = bytearray(rest)
                    if len(line) > _MAX_LINE:
                        raise ValueError("Rust event batch is too large")
                    covered = self._accept(
                        line, client, stopped, send, covered
                    )
                if len(buffer) > _MAX_LINE:
                    raise ValueError("Rust event batch is too large")

    def _accept(self, line, client, stopped, send, covered):
        batch, reconcile, backend, coverage, lost = _decode(
            line,
            self.root,
            self.control,
            PurePosixPath(self.extra.relative_to(self.root))
            if self.extra
            else None,
        )
        lost |= not covered
        if not reconcile and (not coverage or not covered):
            raise ValueError("Rust event coverage was not reconciled")
        if not send(
            client,
            stopped,
            batch,
            atom_source=True,
            reconcile=reconcile,
            coverage_lost=lost,
        ):
            raise _DispatchFailed("Rust event reconciliation was not accepted")
        if coverage and not covered and self.process.poll() is None:
            _mark_watcher(backend, self.process.pid)
        return coverage


def relay_rust_events(client, watcher, stopped, send):
    thread = threading.Thread(
        target=watcher.relay,
        args=(client, stopped, send),
        name="rust-atom-events",
        daemon=True,
    )
    thread.start()
    return thread
