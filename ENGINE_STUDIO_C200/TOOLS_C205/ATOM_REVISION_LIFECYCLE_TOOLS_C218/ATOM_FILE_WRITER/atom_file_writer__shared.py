"""Guard Project mutations and publish complete drafts without overwrites."""

from contextlib import contextmanager
from pathlib import Path
import fcntl
import os
import stat
from uuid import uuid4

import yaml

from .carrier_placement import carrier_destination
from .project_mount_grant import ProjectWriteDenied
from .status_carrier_migration import (
    renamed_status_bytes as renamed_status_bytes,
)
from .transaction import DestinationCollision as DestinationCollision
from .transaction import FileChange as FileChange
from .transaction import TRANSACTION, move_batch, recover_pending


_DIRECTORY = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
_TEMP_ROOT = Path(".anechoic_tmp", "atom_lifecycle")


class AtomFileWriter:
    def __init__(
        self,
        root,
        control_root=None,
        *,
        tier_one="01_TIER_1_ARCHITECTURE",
        write_grant=None,
        record_effect=None,
    ):
        self.root = Path(root).resolve(strict=True)
        self.control_root = (
            self.root if control_root is None else self.root / control_root
        )
        if (
            not self.control_root.is_relative_to(self.root)
            or ".." in self.control_root.relative_to(self.root).parts
        ):
            raise ValueError(
                "Project control directory must be inside the Project"
            )
        if Path(tier_one).name != tier_one or tier_one in {"", ".", ".."}:
            raise ValueError("Tier 1 directory needs one folder name")
        self.tier_one = tier_one
        self._write_grant = write_grant
        self._record_effect = record_effect

    def destination(self, header, summary, owner_directory, owner_context):
        return carrier_destination(
            self.root,
            self.control_root,
            self.tier_one,
            header,
            summary,
            owner_directory,
            owner_context,
        )

    @contextmanager
    def guard(self, preflight=None, *, recover_interrupted=True):
        if self._write_grant is not None:
            self.effect_path(_TEMP_ROOT)
            self.effect_path(_TEMP_ROOT / "write.lock")
            self.effect_path(TRANSACTION)
            if preflight is None:
                raise ValueError("Atom write requires path preflight")
            pending = self.occupied(
                _TEMP_ROOT / "write.lock"
            ) and self.occupied(TRANSACTION)
            try:
                preflight()
            except ProjectWriteDenied:
                raise
            except FileNotFoundError, ValueError:
                if not (recover_interrupted and pending):
                    raise
        with self._directory(_TEMP_ROOT) as directory:
            fd = _open_lock(directory)
            try:
                info = os.fstat(fd)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ProjectWriteDenied(
                        "Atom lifecycle lock must be a regular file with one link"
                    )
                fcntl.flock(fd, fcntl.LOCK_EX)
                if recover_interrupted:
                    recover_pending(self)
                elif self.occupied(TRANSACTION):
                    raise ProjectWriteDenied(
                        "Previous file transaction requires separate settlement"
                    )
                yield
            finally:
                os.close(fd)

    def create(self, destination, header, content):
        destination = self.effect_path(destination)
        if destination.suffix != ".md":
            raise ValueError("Expected a Project-relative Markdown path")
        raw = self.encode(header, content)
        with self._directory(_TEMP_ROOT) as staging:
            with self._directory(destination.parent) as parent:
                _publish(staging, parent, destination.name, raw)
        self.record_effect("create", destination)
        return self.root / destination

    def record_effect(self, operation, path):
        if self._record_effect is not None:
            self._record_effect(
                {"operation": operation, "target": str(path), "state": "known"}
            )

    def changes(self, changes):
        return move_batch(self, tuple(changes))

    def relative(self, path):
        path = Path(path)
        if path.is_absolute():
            path = path.relative_to(self.root)
        if not path.parts or ".." in path.parts:
            raise ValueError("Expected a path inside the Project")
        return path

    def effect_path(self, path):
        try:
            relative = self.relative(path)
        except ValueError as error:
            raise ProjectWriteDenied(str(error)) from error
        absolute = self.root / relative
        resolved = absolute.resolve()
        if not resolved.is_relative_to(self.root):
            raise ProjectWriteDenied(
                "Resolved file effect must stay inside the Project"
            )
        if self._write_grant is not None:
            if resolved != absolute:
                raise ProjectWriteDenied(
                    "Project mount writes require direct paths"
                )
            self._write_grant.check_path(resolved)
        return relative

    def occupied(self, path):
        path = self.relative(path)
        try:
            with self._directory(path.parent, create=False) as directory:
                os.stat(path.name, dir_fd=directory, follow_symlinks=False)
        except FileNotFoundError:
            return False
        return True

    @staticmethod
    def encode(header, content):
        metadata = yaml.safe_dump(header, sort_keys=False, allow_unicode=True)
        return f"---\n{metadata}---\n{content}".encode()

    @contextmanager
    def _directory(self, relative, *, create=True):
        fd = os.open(self.root, _DIRECTORY)
        try:
            for part in relative.parts:
                if create:
                    try:
                        os.mkdir(part, dir_fd=fd)
                    except FileExistsError:
                        pass
                child = os.open(part, _DIRECTORY, dir_fd=fd)
                os.close(fd)
                fd = child
            yield fd
        finally:
            os.close(fd)


def _open_lock(directory):
    flags = os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK
    try:
        return os.open(
            "write.lock",
            flags | os.O_CREAT | os.O_EXCL,
            0o600,
            dir_fd=directory,
        )
    except FileExistsError:
        return os.open("write.lock", flags, dir_fd=directory)


def _publish(staging, parent, name, raw):
    temporary = f"{uuid4().hex}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    fd = os.open(temporary, flags, 0o644, dir_fd=staging)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(
            temporary,
            name,
            src_dir_fd=staging,
            dst_dir_fd=parent,
            follow_symlinks=False,
        )
    finally:
        os.unlink(temporary, dir_fd=staging)
