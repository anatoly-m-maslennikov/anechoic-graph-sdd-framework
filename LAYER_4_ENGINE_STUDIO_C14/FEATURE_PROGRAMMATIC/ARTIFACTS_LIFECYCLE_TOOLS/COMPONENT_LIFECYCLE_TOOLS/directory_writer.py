"""Execute one authorized, non-overwriting Component directory move."""

import ctypes
import errno
import fcntl
import os
import sys
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


@dataclass(frozen=True)
class ComponentDirectoryGrant:
    root: Path
    project: str
    manifest_sha256: str
    component_id: str
    source: PurePosixPath
    destination: PurePosixPath
    basis: tuple[str, str]

    def admit(self, selection, plan, basis):
        if (
            self.root != selection.root
            or self.project != selection.instance_id
            or self.manifest_sha256 != selection.manifest_sha256
            or (self.project, self.component_id, self.source, self.destination)
            != (plan.project, plan.component_id, plan.source, plan.destination)
            or self.basis != basis
            or not self.root.is_absolute()
            or self.root.resolve(strict=True) != self.root
        ):
            raise ValueError(
                "Component directory grant differs from the request"
            )
        control = PurePosixPath(selection.control_relative.as_posix())
        if any(
            path == control or not path.is_relative_to(control)
            for path in (self.source, self.destination)
        ):
            raise ValueError("Component directory is outside the control root")
        declared = selection.parameters.get("project", {}).get(
            "component_destinations", {}
        )
        if (
            not self.source.name.endswith(f"_{self.component_id}")
            or declared.get(self.component_id)
            != self.destination.relative_to(control).as_posix()
        ):
            raise ValueError(
                "Component destination lacks admitted Project authority"
            )


def _rename_exclusive(source_parent, source, target_parent, target):
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform == "darwin":
        operation = getattr(libc, "renameatx_np", None)
        flag = 4  # RENAME_EXCL
    elif sys.platform == "linux":
        operation = getattr(libc, "renameat2", None)
        flag = 1  # RENAME_NOREPLACE
    else:
        operation = None
    if operation is None:
        raise OSError(errno.ENOTSUP, "Exclusive directory rename unavailable")
    operation.argtypes = [
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_uint,
    ]
    operation.restype = ctypes.c_int
    if operation(
        source_parent,
        os.fsencode(source),
        target_parent,
        os.fsencode(target),
        flag,
    ):
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), target)


def _mount_id(fd):
    if sys.platform != "linux":
        return None
    # Device identity does not distinguish Linux bind mounts on the same FS.
    with open(f"/proc/self/fdinfo/{fd}", encoding="ascii") as info:
        for row in info:
            if row.startswith("mnt_id:"):
                return row.split()[1]
    raise OSError(errno.ENOTSUP, "Project directory mount cannot be verified")


class _BoundWriter:
    def __init__(self, grant, stack):
        self.grant = grant
        self.stack = stack
        self.root = self.open(grant.root)
        self.device = os.fstat(self.root).st_dev
        self.mount = _mount_id(self.root)
        fcntl.flock(self.root, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def open(self, path, directory=None):
        fd = os.open(path, _FLAGS, dir_fd=directory)
        self.stack.callback(os.close, fd)
        return fd

    def parent(self, path):
        if path not in (self.grant.source, self.grant.destination):
            raise ValueError("Path is outside the Component directory grant")
        parent = self.root
        for part in path.parts[:-1]:
            parent = self.open(part, parent)
            self.check_device(parent)
        return parent

    def check_device(self, fd):
        info = os.fstat(fd)
        if info.st_dev != self.device or _mount_id(fd) != self.mount:
            raise ValueError("Component directory crosses a mount")
        return info

    def witness_at(self, parent, name):
        try:
            fd = self.open(name, parent)
        except FileNotFoundError:
            return None
        info = self.check_device(fd)
        return f"{info.st_dev}:{info.st_ino}"

    def witness(self, path):
        return self.witness_at(self.parent(path), path.name)

    def move(self, source, destination, witness):
        source_parent = self.parent(source)
        destination_parent = self.parent(destination)
        if self.witness_at(source_parent, source.name) != witness:
            raise ValueError("Component directory changed before rename")
        _rename_exclusive(
            source_parent, source.name, destination_parent, destination.name
        )
        os.fsync(source_parent)
        os.fsync(destination_parent)


class ComponentDirectoryWriter:
    """The C114 capability for two exact paths and one committed basis."""

    def __init__(self, grant, selection, plan, basis):
        grant.admit(selection, plan, basis)
        self.grant = grant
        self.writer = None

    @contextmanager
    def guard(self, project):
        if project != self.grant.project or self.writer is not None:
            raise ValueError("Invalid Component directory guard")
        with ExitStack() as stack:
            self.writer = _BoundWriter(self.grant, stack)
            try:
                yield
            finally:
                self.writer = None

    def witness(self, path):
        return self.writer.witness(path)

    def move(self, source, destination, witness):
        self.writer.move(source, destination, witness)
