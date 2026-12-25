"""Stage carrier moves and roll them back if verification cannot commit."""

from contextlib import contextmanager
from hashlib import file_digest
from pathlib import Path
import json
import os
import stat
from uuid import uuid4

from pydantic.dataclasses import dataclass


TRANSACTION = Path(".anechoic_tmp", "atom_lifecycle", "transaction")
_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK


@dataclass(frozen=True)
class FileChange:
    source: Path
    destination: Path
    header: dict | None = None
    content: str | None = None
    source_digest: str | None = None
    raw: bytes | None = None


class DestinationCollision(FileExistsError):
    def __init__(self, path):
        self.path = Path(path)
        super().__init__(f"Occupied lifecycle destination: {path}")


@contextmanager
def move_batch(writer, changes):
    records = _preflight(writer, changes)
    with writer._directory(TRANSACTION) as staged:
        try:
            for index, (record, change) in enumerate(
                zip(records, changes, strict=True)
            ):
                _stage(writer, staged, record, change, index)
            _write(staged, "plan.new", json.dumps(records).encode())
            os.rename(
                "plan.new", "plan.json", src_dir_fd=staged, dst_dir_fd=staged
            )
            os.fsync(staged)
            _apply(writer, staged, records, changes)
            yield
            _write(staged, "committed", b"")
            os.fsync(staged)
        except BaseException:
            recover_pending(writer)
            raise
    for source, destination in records:
        if source == destination:
            writer.record_effect("modify", source)
        else:
            writer.record_effect("remove", source)
            writer.record_effect("create", destination)
    _discard(writer)


def recover_pending(writer):
    if not writer.occupied(TRANSACTION):
        return
    with writer._directory(TRANSACTION, create=False) as staged:
        if (
            _stat(staged, "committed") is None
            and _stat(staged, "plan.json") is not None
        ):
            with os.fdopen(
                os.open("plan.json", _FLAGS, dir_fd=staged), "rb"
            ) as stream:
                records = json.load(stream)
            for source, destination in records:
                writer.effect_path(source)
                writer.effect_path(destination)
            _rollback(writer, staged, records)
    _discard(writer)


def _preflight(writer, changes):
    records = [
        [
            writer.effect_path(change.source).as_posix(),
            writer.effect_path(change.destination).as_posix(),
        ]
        for change in changes
    ]
    originals = {original for original, _ in records}
    targets = {target for _, target in records}
    if len(originals) != len(records) or len(targets) != len(records):
        raise ValueError("Lifecycle effects contain overlapping paths")
    for target in targets - originals:
        if writer.occupied(target):
            raise DestinationCollision(target)
    return records


def _stage(writer, staged, record, change, index):
    source = writer.relative(record[0])
    with writer._directory(source.parent, create=False) as parent:
        info = _stat(parent, source.name)
        if info is None or not stat.S_ISREG(info.st_mode):
            raise ValueError(
                f"Lifecycle source is missing or is not a regular file: {source}"
            )
        _link(parent, source.name, staged, f"old-{index}")
    _verify_digest(staged, index, change)
    if change.raw is not None:
        _write(staged, f"new-{index}", change.raw)
    elif change.header is None:
        _link(staged, f"old-{index}", staged, f"new-{index}")
    else:
        _write(
            staged,
            f"new-{index}",
            writer.encode(change.header, change.content),
        )


def _verify_digest(staged, index, change):
    if change.source_digest is None:
        return
    fd = os.open(f"old-{index}", _FLAGS, dir_fd=staged)
    with os.fdopen(fd, "rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != change.source_digest:
            raise ValueError(f"Lifecycle source changed: {change.source}")


def _apply(writer, staged, records, changes):
    for index, (source, _) in enumerate(records):
        path = writer.relative(source)
        with writer._directory(path.parent, create=False) as parent:
            if not _same(parent, path.name, staged, f"old-{index}"):
                raise ValueError(
                    f"Lifecycle source changed before move: {source}"
                )
            _verify_digest(staged, index, changes[index])
            os.unlink(path.name, dir_fd=parent)
    for index, (_, target) in enumerate(records):
        path = writer.relative(target)
        with writer._directory(path.parent) as parent:
            try:
                _link(staged, f"new-{index}", parent, path.name)
            except FileExistsError as error:
                raise DestinationCollision(path) from error


def _rollback(writer, staged, records):
    for index, (_, target) in enumerate(records):
        path = writer.relative(target)
        try:
            with writer._directory(path.parent, create=False) as parent:
                if _same(parent, path.name, staged, f"new-{index}"):
                    os.unlink(path.name, dir_fd=parent)
        except FileNotFoundError:
            continue
    for index, (source, _) in enumerate(records):
        path = writer.relative(source)
        with writer._directory(path.parent) as parent:
            if _stat(parent, path.name) is None:
                _link(staged, f"old-{index}", parent, path.name)
            elif not _same(parent, path.name, staged, f"old-{index}"):
                raise RuntimeError(
                    f"Lifecycle rollback needs recovery at {source}"
                )


def _discard(writer):
    with writer._directory(TRANSACTION.parent, create=False) as parent:
        discard = f"finished-{uuid4().hex}"
        os.rename(
            TRANSACTION.name, discard, src_dir_fd=parent, dst_dir_fd=parent
        )
        with writer._directory(
            TRANSACTION.parent / discard, create=False
        ) as staged:
            for entry in os.listdir(staged):
                os.unlink(entry, dir_fd=staged)
        os.rmdir(discard, dir_fd=parent)


def _stat(directory, name):
    try:
        return os.stat(name, dir_fd=directory, follow_symlinks=False)
    except FileNotFoundError:
        return None


def _same(first_dir, first, second_dir, second):
    lhs = _stat(first_dir, first)
    rhs = _stat(second_dir, second)
    return lhs is not None and rhs is not None and os.path.samestat(lhs, rhs)


def _link(source_dir, source, target_dir, target):
    os.link(
        source,
        target,
        src_dir_fd=source_dir,
        dst_dir_fd=target_dir,
        follow_symlinks=False,
    )


def _write(directory, name, raw):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    fd = os.open(name, flags, 0o644, dir_fd=directory)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
