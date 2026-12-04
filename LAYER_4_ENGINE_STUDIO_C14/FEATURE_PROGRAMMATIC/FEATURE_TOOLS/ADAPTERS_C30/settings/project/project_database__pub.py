"Project database location and migration from the former Workbench location."

from pathlib import Path
import os
import shutil
import stat
import tempfile

PROJECT_DATABASE = Path(".anechoic_runtime/db/project.duckdb")
LEGACY_DATABASE = Path(".anechoic_runtime/workbench/projection.duckdb")
_DIRECTORY_ERROR = (
    "Project database paths must use the Project runtime directory directly"
)


def console_state_path(root: Path) -> Path:
    """Select one state directory without moving or creating it."""
    runtime = root / ".anechoic_runtime"
    current = runtime / "iwe_console"
    legacy = runtime / "workbench"
    if any(
        path.is_symlink() or (path.exists() and not path.is_dir())
        for path in (runtime, current, legacy)
    ):
        raise ValueError(
            "IWE Console state must use Project runtime directories directly"
        )
    if legacy.exists():
        if current.exists():
            raise ValueError(
                "Both IWE Console and Workbench state directories exist"
            )
        return legacy
    return current


def _check_database_files(database: Path) -> None:
    for path in (database, database.with_name(database.name + ".wal")):
        if path.resolve() != path:
            raise ValueError(_DIRECTORY_ERROR)
        try:
            info = path.lstat()
        except FileNotFoundError:
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(_DIRECTORY_ERROR)


def migrate_project_database(root: Path) -> Path:
    target = root / PROJECT_DATABASE
    legacy = console_state_path(root) / LEGACY_DATABASE.name
    spill = target.parent / "duckdb-temp"
    for directory in (target.parent, spill):
        if directory.is_symlink() or (
            directory.exists() and not directory.is_dir()
        ):
            raise ValueError(_DIRECTORY_ERROR)
    for database in (target, legacy):
        _check_database_files(database)
    if target.exists() or not legacy.exists():
        return target
    import duckdb

    target.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(legacy)) as connection:
        connection.execute("CHECKPOINT")
        descriptor, temporary = tempfile.mkstemp(
            prefix=".project-migration-", dir=target.parent
        )
        try:
            with (
                os.fdopen(descriptor, "wb") as output,
                legacy.open("rb") as source,
            ):
                shutil.copyfileobj(source, output)
                output.flush()
                os.fsync(output.fileno())
            try:
                os.link(temporary, target)
            except FileExistsError:
                pass
        finally:
            os.unlink(temporary)
    _check_database_files(target)
    return target


def live_project_database(root: Path) -> Path:
    """Select one existing Project file or the path of a new Project file."""
    target = root / PROJECT_DATABASE
    legacy = console_state_path(root) / LEGACY_DATABASE.name
    for database in (target, legacy):
        _check_database_files(database)
    existing = [database for database in (target, legacy) if database.exists()]
    if len(existing) > 1:
        raise ValueError("Project has two candidate database files")
    return existing[0] if existing else target


def provision_live_project_database(root: Path) -> Path:
    """Create an empty database only when this Project has no database."""
    import fcntl

    target = root / PROJECT_DATABASE
    directory = target.parent
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = directory.stat()
    if (
        directory.resolve(strict=True) != directory
        or info.st_uid != os.getuid()
        or info.st_mode & 0o022
    ):
        raise ValueError(_DIRECTORY_ERROR)

    lock = os.open(
        directory / ".project-owner.lock",
        os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW,
        0o600,
    )
    with os.fdopen(lock, "a+b") as guard:
        fcntl.flock(guard, fcntl.LOCK_EX)
        database = live_project_database(root)
        if not database.exists():
            import duckdb

            with duckdb.connect(str(database), config={"threads": 1}) as owner:
                owner.execute("CHECKPOINT")
            database.chmod(0o600)
        return database
