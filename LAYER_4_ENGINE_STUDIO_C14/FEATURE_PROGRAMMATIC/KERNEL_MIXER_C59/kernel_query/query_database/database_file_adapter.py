"""Open the Project DuckDB connection with the configured storage."""

from pathlib import Path
from typing import Any

from ...errors import WorkbenchUnavailableError


def open_database(
    extension_directory: Path | None, database_path: Path | None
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
    return duckdb.connect(database, config=config)
