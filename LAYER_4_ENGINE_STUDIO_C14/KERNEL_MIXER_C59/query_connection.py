"""Open and secure a Workbench DuckDB connection."""

from pathlib import Path
from typing import Any

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import attach_framework  # fmt: skip
from .errors import WorkbenchUnavailableError
from .journal_table import initialize_journal


def _connect(
    extension_directory: Path | None,
    database_path: Path | None,
    journal_path: Path | None = None,
    journal_disk: bool = False,
) -> Any:
    try:
        import duckdb
    except ImportError as exc:
        raise WorkbenchUnavailableError(
            "DuckDB runtime is unavailable"
        ) from exc
    config: dict[str, str | bool | int | float | list[str]] = {
        "temp_directory": "",
        "memory_limit": "256MB",
    }
    database = ":memory:"
    if database_path is not None:
        database_path.parent.mkdir(parents=True, exist_ok=True)
        spill_directory = database_path.parent / "duckdb-temp"
        spill_directory.mkdir(exist_ok=True)
        database = str(database_path)
        config["temp_directory"] = str(spill_directory)
    if extension_directory is not None:
        config["extension_directory"] = str(extension_directory)
    connection = duckdb.connect(database, config=config)
    _initialize_connection(
        connection, database_path, journal_path, journal_disk
    )
    return connection


def _initialize_connection(
    connection, database_path, journal_path, journal_disk
):
    try:
        connection.execute("LOAD duckpgq")
        connection.execute("SET active_grammar_extensions = ['duckpgq']")
    except Exception as exc:
        connection.close()
        raise WorkbenchUnavailableError(
            "DuckPGQ runtime initialization failed"
        ) from exc
    try:
        initialize_journal(
            connection, database_path, journal_path, journal_disk
        )
    except Exception as exc:
        connection.close()
        raise WorkbenchUnavailableError(
            f"Work Journal database initialization failed: {exc}"
        ) from exc
    try:
        attach_framework(connection)
    except Exception as exc:
        connection.close()
        raise WorkbenchUnavailableError(
            f"Framework database initialization failed: {exc}"
        ) from exc
    try:
        connection.execute("SET enable_external_access = false")
        connection.execute("SET autoinstall_known_extensions = false")
        connection.execute("SET autoload_known_extensions = false")
        connection.execute("SET lock_configuration = true")
    except Exception as exc:
        connection.close()
        raise WorkbenchUnavailableError(
            "DuckPGQ runtime initialization failed"
        ) from exc


def _validate_settings(
    result_ttl_seconds,
    schema_mode,
    inline_result_limit_kib,
    journal_disk,
    journal_path,
):
    if type(result_ttl_seconds) is not int or result_ttl_seconds <= 0:
        raise ValueError("result_ttl_seconds must be a positive integer")
    if type(schema_mode) is not int or schema_mode not in {1, 2}:
        raise ValueError("workbench.schema_mode must be 1 or 2")
    if type(inline_result_limit_kib) is not int or inline_result_limit_kib < 1:
        raise ValueError(
            "workbench.inline_result_limit_kib must be a positive integer"
        )
    if type(journal_disk) is not bool or (
        journal_disk and journal_path is None
    ):
        raise ValueError("disk journal requires a journal_path")
