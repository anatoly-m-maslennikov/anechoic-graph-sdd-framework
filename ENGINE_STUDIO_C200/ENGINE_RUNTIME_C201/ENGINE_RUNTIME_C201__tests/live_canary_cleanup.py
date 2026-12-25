"""Private AN-S-4737@3 file and evidence guard, not a release gate or tool.

The caller must have authorized the live canary after the real gates, and
must keep other Project writers quiescent throughout. POSIX unlink has no
compare-and-delete primitive; this is not safe against concurrent writers.
The journal is an audit trail, never a replay or cleanup manifest.
"""

import json
import os
import re
import stat
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path

_DIR = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
_READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
_OPERATIONS = ("create", "status", "revise", "copy")


class CanaryUnsettled(RuntimeError):
    """Do not repeat the run or infer which effects need manual settlement."""


@contextmanager
def _directory(root, relative=Path()):
    fd = os.open(root.anchor, _DIR)
    try:
        for part in (*root.parts[1:], *relative.parts):
            child = os.open(part, _DIR, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def _directory_id(fd):
    info = os.fstat(fd)
    return info.st_dev, info.st_ino


def _canonical_directory(path):
    if (
        not path.is_absolute()
        or path.resolve(strict=True) != path
        or ".." in path.parts
    ):
        raise ValueError(f"Expected a canonical directory: {path}")
    with _directory(path) as fd:
        return _directory_id(fd)


class Evidence:
    """Append-only per-run evidence beneath the repository's ignored scratch."""

    def __init__(self, repository, run_id):
        if not re.fullmatch(r"[a-f0-9]{32}", run_id):
            raise ValueError("Expected a unique lowercase hex run ID")
        repository = Path(repository)
        _canonical_directory(repository)
        base = repository / ".anechoic_tmp/live-project-canary"
        # The ignored scratch path must not be redirected to another tree.
        for directory in (base.parent, base):
            directory.mkdir(mode=0o700, exist_ok=True)
            _canonical_directory(directory)
        self.directory = base / run_id
        self.directory.mkdir(mode=0o700)
        with _directory(self.directory) as parent:
            fd = os.open(
                "events.jsonl",
                os.O_WRONLY | os.O_CREAT | os.O_EXCL,
                mode=0o600,
                dir_fd=parent,
            )
            self._stream = os.fdopen(fd, "w", encoding="utf-8")
            os.fsync(parent)
        with _directory(base) as parent:
            os.fsync(parent)
        self.run_id = run_id

    def record(self, event, **fields):
        # Callers supply only selected, non-secret fields, never MCP replies.
        self._stream.write(
            json.dumps({"event": event, **fields}, sort_keys=True) + "\n"
        )
        self._stream.flush()
        os.fsync(self._stream.fileno())

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self._stream.close()


@dataclass(frozen=True)
class _Pin:
    path: str
    atom_id: str
    parent: tuple[int, int]
    file: tuple[int, int, int, int, int]
    digest: str


def _file_id(info):
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise CanaryUnsettled("Expected an ordinary single-link carrier")
    return (
        info.st_dev,
        info.st_ino,
        info.st_size,
        info.st_mtime_ns,
        info.st_ctime_ns,
    )


def _snapshot(parent, path, atom_id):
    fd = os.open(path.name, _READ, dir_fd=parent)
    with os.fdopen(fd, "rb") as stream:
        identity = _file_id(os.fstat(stream.fileno()))
        raw = stream.read()
        if _file_id(os.fstat(stream.fileno())) != identity:
            raise CanaryUnsettled(f"Carrier changed during read: {path}")
    try:
        info = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
    except OSError as error:
        raise CanaryUnsettled(
            f"Carrier path became unreadable: {path}"
        ) from error
    if _file_id(info) != identity:
        raise CanaryUnsettled(f"Carrier path changed during read: {path}")
    return raw, _Pin(
        str(path),
        atom_id,
        _directory_id(parent),
        identity,
        sha256(raw).hexdigest(),
    )


class ConfirmedQueryFileCleanup:
    """Delete only one verified CSV returned by the canary's selected Project.

    No file is selected by a pattern, and a failed verification deliberately
    leaves the returned path untouched for operator settlement.
    """

    def __init__(self, root, evidence):
        self.root = Path(root)
        self._root_id = _canonical_directory(self.root)
        self.evidence = evidence

    def cleanup(self, path, verified_bytes):
        path = Path(path)
        try:
            relative = path.relative_to(self.root)
        except ValueError as error:
            raise CanaryUnsettled("CSV result is outside the selected Project") from error
        if (
            relative.parent != Path(".anechoic_tmp/query_results")
            or relative.suffix != ".csv"
        ):
            raise CanaryUnsettled("CSV result path is not an exact query result file")
        self._check_root()
        with _directory(self.root, relative.parent) as parent:
            raw, pin = _snapshot(parent, relative, "query-result")
            if raw != verified_bytes:
                raise CanaryUnsettled("CSV result changed after verification")
            self.evidence.record(
                "query_csv_confirmed",
                path=str(relative),
                digest=pin.digest,
            )
            os.unlink(relative.name, dir_fd=parent)
            os.fsync(parent)
            try:
                os.stat(relative.name, dir_fd=parent, follow_symlinks=False)
            except FileNotFoundError:
                pass
            else:
                raise CanaryUnsettled("Confirmed CSV result remains after unlink")
        self.evidence.record("query_csv_cleanup_verified", path=str(relative))

    def _check_root(self):
        with _directory(self.root) as fd:
            if _directory_id(fd) != self._root_id:
                raise CanaryUnsettled("Project root changed before CSV cleanup")


class CanaryFiles:
    """Record four serial verified effects; only a complete run can clean up.

    Use ``with files.effect(operation):`` around each single MCP write and
    local verification, then call ``confirm`` inside it with the exact bytes
    verified by the caller. Use ``finish`` only after the helper returns from
    the final read settlement. No cleanup is triggered by an exception.
    """

    def __init__(self, root, control, component_directory, evidence):
        self.root = Path(root)
        self._root_id = _canonical_directory(self.root)
        self._control = Path(control).relative_to(self.root)
        if not self._control.parts:
            raise ValueError(
                "Expected a declared control directory beneath the Project"
            )
        self._component = Path(component_directory).relative_to(control)
        self._owner = self._control / self._component
        self._control_id = _canonical_directory(self.root / self._control)
        self._owner_id = _canonical_directory(self.root / self._owner)
        self.evidence = evidence
        self.marker = f"Studio live canary {evidence.run_id}"
        self._slug = f"studio-live-canary-{evidence.run_id}"
        self._pins = {}
        self._step = None
        self._stopped = False

    def expected_path(self, atom_id, version, status):
        if not re.fullmatch(r"[A-Z][A-Z0-9]*-S-[0-9]+", atom_id):
            raise CanaryUnsettled("Unexpected Specification Atom ID")
        if (version, status) not in {(1, "draft"), (1, "ready"), (2, "draft")}:
            raise CanaryUnsettled("Unexpected canary revision")
        directory, ref = (
            ("02_ready", atom_id)
            if status == "ready"
            else ("01_draft", f"{atom_id}@{version}-draft")
        )
        return (
            self.root
            / self._owner
            / directory
            / f"{ref}-SPEC-DECISION--{self._slug}.md"
        )

    def _check_scope(self):
        for relative, expected in (
            (Path(), self._root_id),
            (self._control, self._control_id),
            (self._owner, self._owner_id),
        ):
            with _directory(self.root, relative) as fd:
                if _directory_id(fd) != expected:
                    raise CanaryUnsettled(
                        f"Project canary directory changed: {relative}"
                    )

    def _absent(self, relative):
        try:
            with _directory(self.root, relative.parent) as parent:
                os.stat(relative.name, dir_fd=parent, follow_symlinks=False)
        except FileNotFoundError:
            return
        raise CanaryUnsettled(f"Expected path to be absent: {relative}")

    @contextmanager
    def effect(self, operation):
        if (
            self._stopped
            or self._step is not None
            or len(self._pins) >= len(_OPERATIONS)
            or operation != _OPERATIONS[len(self._pins)]
        ):
            raise CanaryUnsettled(
                "Canary effect is out of order or cannot be repeated"
            )
        self._step = operation
        try:
            self._check_scope()
            if operation == "status":
                created = self._pins["create"]
                self._verify(created)
                ready = self.expected_path(created.atom_id, 1, "ready")
                self._absent(ready.relative_to(self.root))
            self.evidence.record("effect_begin", operation=operation)
            yield
            if operation not in self._pins:
                raise CanaryUnsettled(f"Unconfirmed {operation} effect")
        except BaseException:
            self._stopped = True
            self.evidence.record("effect_unsettled", operation=operation)
            raise
        finally:
            self._step = None

    def confirm(self, atom_id, path, verified_bytes):
        operation = self._step
        if operation is None or operation in self._pins or self._stopped:
            raise CanaryUnsettled("No pending canary effect to confirm")
        version, status = (
            (2 if operation == "revise" else 1),
            ("ready" if operation == "status" else "draft"),
        )
        original = self._pins.get("create")
        if original is not None and (atom_id == original.atom_id) != (
            operation != "copy"
        ):
            raise CanaryUnsettled(f"Unexpected Atom identity for {operation}")
        if path != self.expected_path(atom_id, version, status):
            raise CanaryUnsettled(
                f"Unexpected exact carrier path for {operation}"
            )
        relative = path.relative_to(self.root)
        with _directory(self.root, relative.parent) as parent:
            raw, pin = _snapshot(parent, relative, atom_id)
        if raw != verified_bytes or self.marker.encode() not in raw:
            raise CanaryUnsettled(
                f"Carrier no longer matches verified {operation} content"
            )
        if operation == "status":
            self._absent(Path(self._pins["create"].path))
        self.evidence.record(
            "effect_confirmed", operation=operation, **asdict(pin)
        )
        self._pins[operation] = pin

    def _verify_open(self, parent, pin):
        _, current = _snapshot(parent, Path(pin.path), pin.atom_id)
        if current != pin:
            raise CanaryUnsettled(f"Canary carrier drift: {pin.path}")

    def _verify(self, pin):
        with _directory(self.root, Path(pin.path).parent) as parent:
            self._verify_open(parent, pin)

    def finish(self, *, settle_present, settle_absent):
        """Recheck exactly the confirmed effects, unlink once, verify absence.

        Both callbacks receive the exact two Atom IDs. They must use only
        query_run to confirm, respectively, the exact three expected current
        rows and zero rows. A callback raises on uncertain read settlement.
        """
        if (
            self._stopped
            or self._step is not None
            or tuple(self._pins) != _OPERATIONS
        ):
            raise CanaryUnsettled("Incomplete effects: no cleanup authorized")
        self._stopped = True
        created, ready, revised, copied = self._pins.values()
        ids = (created.atom_id, copied.atom_id)
        targets = (copied, revised, ready)
        phase = "preflight"
        try:
            settle_present(ids)
            self._check_scope()
            self._absent(Path(created.path))
            for pin in targets:
                self._verify(pin)
            self.evidence.record(
                "cleanup_preflight", paths=[pin.path for pin in targets]
            )
            phase = "unlink"
            for pin in targets:
                self._check_scope()
                path = Path(pin.path)
                with _directory(self.root, path.parent) as parent:
                    self._verify_open(parent, pin)
                    self.evidence.record("unlink_begin", path=pin.path)
                    os.unlink(path.name, dir_fd=parent)
                    os.fsync(parent)
                self.evidence.record("unlinked", path=pin.path)
            phase = "verify_absence"
            settle_absent(ids)
            self._check_scope()
            for pin in (*targets, created):
                self._absent(Path(pin.path))
            self.evidence.record("cleanup_verified", atom_ids=ids)
        except BaseException as error:
            self.evidence.record(
                "cleanup_unsettled", phase=phase, error=type(error).__name__
            )
            raise CanaryUnsettled(
                f"Canary cleanup unsettled during {phase}; no retry or rollback"
            ) from error
