"""Create a closed query generation from the Python-owned working database."""

from contextlib import nullcontext
from hashlib import sha256
import os
from pathlib import Path
import stat
from uuid import uuid4


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)


def _copy_database(source, temporary, expected_identity):
    source_fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW)
    target_fd = None
    try:
        before = os.fstat(source_fd)
        current = source.lstat()
        if (
            not stat.S_ISREG(before.st_mode)
            or (before.st_dev, before.st_ino) != expected_identity
            or _identity(before) != _identity(current)
        ):
            raise ValueError("Working database identity changed")
        target_fd = os.open(
            temporary,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
        )
        while chunk := os.read(source_fd, 1024 * 1024):
            view = memoryview(chunk)
            while view:
                written = os.write(target_fd, view)
                if written <= 0:
                    raise OSError("Generation write made no progress")
                view = view[written:]
        os.fsync(target_fd)
        after = os.fstat(source_fd)
        if _identity(before) != _identity(after) or _identity(
            after
        ) != _identity(source.lstat()):
            raise ValueError("Working database changed during generation copy")
    finally:
        if target_fd is not None:
            os.close(target_fd)
        os.close(source_fd)


def _snapshot_journal(store, target):
    if store._journal_source is None:
        return
    import duckdb

    config = {}
    if store._extension_directory is not None:
        config["extension_directory"] = str(store._extension_directory)
    connection = duckdb.connect(str(target), config=config)
    try:
        connection.execute("LOAD duckpgq")
        connection.execute("BEGIN TRANSACTION")
        try:
            connection.execute("DROP VIEW ops.work_journal")
            connection.execute("DROP VIEW main.work_journal")
            connection.execute(
                "CREATE TABLE main.work_journal (record_id VARCHAR PRIMARY KEY, "
                "position BIGINT NOT NULL, author VARCHAR NOT NULL, "
                "local_date VARCHAR NOT NULL, event JSON NOT NULL)"
            )
            rows = store._connection.execute(
                "SELECT record_id, position, author, local_date, event "
                "FROM journal_store.main.work_journal ORDER BY position"
            )
            while batch := rows.fetchmany(128):
                connection.executemany(
                    "INSERT INTO main.work_journal VALUES (?, ?, ?, ?, ?)",
                    batch,
                )
            connection.execute(
                "CREATE VIEW ops.work_journal AS SELECT * FROM main.work_journal"
            )
            connection.execute("COMMIT")
        except BaseException:
            connection.execute("ROLLBACK")
            raise
        connection.execute("CHECKPOINT")
    finally:
        connection.close()


def _source_basis(connection, instance_id):
    if instance_id is None:
        return None
    rows = connection.execute(
        "SELECT source_generation FROM int.formal_committed_basis "
        "WHERE instance_id = ?",
        [instance_id],
    ).fetchmany(2)
    if len(rows) != 1 or not isinstance(rows[0][0], str):
        raise ValueError("Generation source basis is unavailable")
    return rows[0][0]


def snapshot_generation(store, *, instance_id=None):
    """Freeze one generation; retain private scratch on failure until settlement."""
    source = store._database_path
    if source is None or not source.is_absolute():
        raise ValueError("A file-backed working database is required")
    parent = source.parent
    info = parent.stat()
    if (
        parent.resolve(strict=True) != parent
        or not stat.S_ISDIR(info.st_mode)
        or info.st_uid != os.getuid()
        or info.st_mode & 0o077
    ):
        raise ValueError("Generation directory is unavailable or unsafe")
    name = uuid4().hex
    temporary = parent / f".generation-{name}.tmp"
    target = parent / f"generation-{name}.duckdb"
    sessions = store._result_sessions
    with store._lock:
        if not store._available:
            raise ValueError("Working database is unavailable")
        with sessions.exclusive() if sessions is not None else nullcontext():
            try:
                store._connection.execute("CHECKPOINT")
                expected = getattr(store, "_generation_identity", None)
                if expected is None:
                    raise ValueError(
                        "Working database identity is unavailable"
                    )
                basis = _source_basis(store._connection, instance_id)
                _copy_database(source, temporary, expected)
                _snapshot_journal(store, temporary)
                wal = Path(str(temporary) + ".wal")
                if wal.exists() or wal.is_symlink():
                    raise ValueError("Generation WAL is unsettled")
                with temporary.open("rb") as stream:
                    digest = sha256()
                    while chunk := stream.read(1024 * 1024):
                        digest.update(chunk)
                    generated = os.fstat(stream.fileno())
                os.link(temporary, target, follow_symlinks=False)
                linked = target.lstat()
                if _identity(generated) != _identity(linked):
                    raise ValueError("Generation identity changed")
                temporary.unlink()
                return {
                    "path": str(target),
                    "device": linked.st_dev,
                    "inode": linked.st_ino,
                    "size": linked.st_size,
                    "sha256": digest.hexdigest(),
                    **(
                        {"source_generation": basis}
                        if instance_id is not None
                        else {}
                    ),
                }
            except BaseException:
                raise
