"""Persist raw import scans on the Workbench connection."""

from __future__ import annotations

from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    ImportSite,
    Source,
)


_CACHE_VERSION = 5
_SCHEMA = "_anechoic_import_cache"
_VERSION = "ops.realization_scan_cache_version"
_SITES = "int.realization_import_sites"


def _exists(connection) -> bool:
    return bool(
        connection.execute(
            "SELECT count(*) FROM information_schema.schemata WHERE "
            "catalog_name = current_database() AND schema_name = ?",
            [_SCHEMA],
        ).fetchone()[0]
    )


def _compatible(connection) -> bool:
    return connection.execute(
        f"SELECT version FROM {_SCHEMA}.version"
    ).fetchall() == [(_CACHE_VERSION,)]


def read_import_paths(connection) -> list[str]:
    if not _exists(connection) or not _compatible(connection):
        return []
    return [
        path
        for (path,) in connection.execute(
            f"SELECT path FROM {_SCHEMA}.sources"
        ).fetchall()
    ]


def read_import_sources(connection) -> dict[str, Source]:
    """Return a compatible snapshot, or an empty one when none exists."""
    if not _exists(connection) or not _compatible(connection):
        return {}
    sites: dict[str, list[ImportSite]] = {}
    for (
        path,
        module,
        name,
        level,
        line,
        column,
        type_only,
        previous_image,
    ) in connection.execute(
        'SELECT path, module, name, level, line, "column", type_only, '
        f"previous_image FROM {_SCHEMA}.sites ORDER BY path, ordinal"
    ).fetchall():
        sites.setdefault(path, []).append(
            ImportSite(
                module, name, level, line, column, type_only, previous_image
            )
        )
    return {
        path: Source(
            language,
            status,
            signature,
            tuple(sites.get(path, ())),
            error_message,
        )
        for path, language, status, signature, error_message in connection.execute(
            "SELECT path, language, status, signature, error_message "
            f"FROM {_SCHEMA}.sources"
        ).fetchall()
    }


def clear_import_sources(connection) -> None:
    """Remove the snapshot inside the caller's transaction."""
    connection.execute(f"DROP SCHEMA IF EXISTS {_SCHEMA} CASCADE")
    connection.execute(f"DROP TABLE IF EXISTS {_VERSION}")
    connection.execute(f"DROP TABLE IF EXISTS {_SITES}")


def _create_import_cache(connection):
    connection.execute(f"CREATE SCHEMA {_SCHEMA}")
    connection.execute(
        f"CREATE TABLE {_SCHEMA}.sources (path VARCHAR PRIMARY KEY, "
        "language VARCHAR NOT NULL, status VARCHAR NOT NULL, "
        "signature VARCHAR NOT NULL, error_message VARCHAR)"
    )
    _create_scan_roles(connection)
    connection.execute(f"INSERT INTO {_VERSION} VALUES (?)", [_CACHE_VERSION])
    _cache_aliases(connection)


def _create_scan_roles(connection):
    connection.execute("CREATE SCHEMA IF NOT EXISTS int")
    connection.execute("CREATE SCHEMA IF NOT EXISTS ops")
    connection.execute(f"CREATE TABLE {_VERSION} (version INTEGER NOT NULL)")
    connection.execute(
        f"CREATE TABLE {_SITES} (path VARCHAR NOT NULL, "
        "ordinal INTEGER NOT NULL, module VARCHAR NOT NULL, name VARCHAR, "
        "level INTEGER NOT NULL, line INTEGER NOT NULL, "
        '"column" INTEGER NOT NULL, type_only BOOLEAN NOT NULL, '
        "previous_image BOOLEAN NOT NULL, PRIMARY KEY (path, ordinal))"
    )


def _cache_aliases(connection):
    connection.execute(
        f"CREATE VIEW {_SCHEMA}.version AS SELECT * FROM {_VERSION}"
    )
    connection.execute(
        f"CREATE VIEW {_SCHEMA}.sites AS SELECT * FROM {_SITES}"
    )


def _migrate_scan_roles(connection):
    legacy = connection.execute(
        "SELECT 1 FROM information_schema.tables "
        "WHERE table_catalog = current_database() AND table_schema = ? "
        "AND table_name = 'version' AND table_type = 'BASE TABLE'",
        [_SCHEMA],
    ).fetchone()
    if legacy:
        _create_scan_roles(connection)
        connection.execute(
            f"INSERT INTO {_VERSION} SELECT * FROM {_SCHEMA}.version"
        )
        connection.execute(
            f"INSERT INTO {_SITES} SELECT * FROM {_SCHEMA}.sites"
        )
        connection.execute(f"DROP TABLE {_SCHEMA}.version")
        connection.execute(f"DROP TABLE {_SCHEMA}.sites")
        _cache_aliases(connection)


def _write_sources(connection, sources, changed):
    rows = [
        (
            path,
            source.language,
            source.status,
            source.signature,
            source.error_message,
        )
        for path, source in sources.items()
        if path in changed
    ]
    if rows:
        connection.execute(
            f"INSERT INTO {_SCHEMA}.sources SELECT "
            "unnest(?), unnest(?), unnest(?), unnest(?), unnest(?)",
            [list(column) for column in zip(*rows, strict=True)],
        )


def _write_sites(connection, sources, changed):
    rows = [
        (
            path,
            ordinal,
            site.module,
            site.name,
            site.level,
            site.line,
            site.column,
            site.type_only,
            site.previous_image,
        )
        for path, source in sources.items()
        if path in changed
        for ordinal, site in enumerate(source.imports)
    ]
    if rows:
        connection.execute(
            f"INSERT INTO {_SITES} SELECT unnest(?), unnest(?), unnest(?), "
            "unnest(?), unnest(?), unnest(?), unnest(?), unnest(?), unnest(?)",
            [list(column) for column in zip(*rows, strict=True)],
        )


def replace_import_sources(
    connection,
    sources: dict[str, Source],
    previous: dict[str, Source] | None = None,
) -> None:
    """Replace the snapshot inside the caller's transaction."""
    if _exists(connection) and not _compatible(connection):
        clear_import_sources(connection)
        previous = {}
    if not _exists(connection):
        previous = {}
        _create_import_cache(connection)
    else:
        _migrate_scan_roles(connection)
    if previous is None:
        previous = read_import_sources(connection)
    changed = {
        path
        for path in sources.keys() | previous.keys()
        if sources.get(path) != previous.get(path)
    }
    if not changed:
        return
    for table in (_SITES, f"{_SCHEMA}.sources"):
        connection.execute(
            f"DELETE FROM {table} WHERE path IN (SELECT unnest(?))",
            [list(changed)],
        )
    _write_sources(connection, sources, changed)
    _write_sites(connection, sources, changed)
