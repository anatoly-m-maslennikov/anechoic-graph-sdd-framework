"""Persist the current Project's captured Atom facts before admission."""

from itertools import batched
from pathlib import Path
from uuid import uuid4

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.source_row__pub import (
    canonical,
    canonical_row,
)

_SCHEMA = (
    "CREATE SCHEMA IF NOT EXISTS src",
    "CREATE SCHEMA IF NOT EXISTS stg",
    "CREATE SCHEMA IF NOT EXISTS ops",
    """
    CREATE TABLE IF NOT EXISTS src.atom_carriers (
        relative_path VARCHAR PRIMARY KEY, sha256 VARCHAR,
        observed_version BIGINT[], classified_template VARCHAR,
        read_error VARCHAR
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS stg.atoms (
        relative_path VARCHAR PRIMARY KEY, atom_id VARCHAR NOT NULL,
        exact_ref VARCHAR NOT NULL, status_group VARCHAR NOT NULL,
        parsed JSON NOT NULL, body BLOB NOT NULL, containment JSON NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ops.ingestion_issues_atoms (
        ordinal BIGINT PRIMARY KEY, relative_path VARCHAR, code VARCHAR NOT NULL,
        message VARCHAR NOT NULL, atom_ref VARCHAR, related_paths VARCHAR[] NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ops.source_generations (
        scope VARCHAR PRIMARY KEY, generation UUID NOT NULL,
        manifest_sha256 VARCHAR NOT NULL, model_sha256 VARCHAR,
        capture_mode VARCHAR NOT NULL, carrier_count BIGINT NOT NULL,
        parsed_count BIGINT NOT NULL, issue_count BIGINT NOT NULL
    )
    """,
)

_CARRIER = """
INSERT INTO src.atom_carriers
SELECT row.relative_path, row.sha256, row.observed_version,
    row.classified_template, row.read_error
FROM unnest(?::STRUCT(relative_path VARCHAR, sha256 VARCHAR,
    observed_version BIGINT[], classified_template VARCHAR,
    read_error VARCHAR)[]) AS rows(row)
"""
_ATOM = """
INSERT INTO stg.atoms
SELECT row.relative_path, row.atom_id, row.exact_ref, row.status_group,
    row.parsed, row.body, row.containment
FROM unnest(?::STRUCT(relative_path VARCHAR, atom_id VARCHAR, exact_ref VARCHAR,
    status_group VARCHAR, parsed JSON, body BLOB, containment JSON)[]) AS rows(row)
"""
_ISSUE = """
INSERT INTO ops.ingestion_issues_atoms
SELECT row.ordinal, row.relative_path, row.code, row.message, row.atom_ref,
    row.related_paths
FROM unnest(?::STRUCT(ordinal BIGINT, relative_path VARCHAR, code VARCHAR,
    message VARCHAR, atom_ref VARCHAR, related_paths VARCHAR[])[]) AS rows(row)
"""
_GENERATION = """
INSERT OR REPLACE INTO ops.source_generations
VALUES ('atoms', ?::UUID, ?, ?, ?, ?, ?, ?)
"""
_BATCH_ROWS = 256
_BATCH_BYTES = 2 * 1024**2


def _write(connection, sql, rows):
    batch = []
    size = 0
    for row in rows:
        length = sum(
            len(value)
            for value in row.values()
            if isinstance(value, (str, bytes))
        )
        if batch and (
            len(batch) == _BATCH_ROWS or size + length > _BATCH_BYTES
        ):
            connection.execute(sql, [batch])
            batch, size = [], 0
        batch.append(row)
        size += length
    if batch:
        connection.execute(sql, [batch])


def _carriers(capture, root):
    versions = {
        Path(path).relative_to(root).as_posix(): version
        for path, version in capture.versions.items()
    }
    return {
        path: {
            "relative_path": path,
            "sha256": capture.carrier_hashes.get(path),
            "observed_version": versions.get(path),
            "classified_template": capture.classified_templates.get(path),
            "read_error": capture.errors.get(path),
        }
        for path in versions.keys()
        | capture.carrier_hashes.keys()
        | capture.errors.keys()
    }


def _parsed(capture):
    return {
        row["source_path"]: (row, edge)
        for row, edge in zip(capture.atoms, capture.containment, strict=True)
    }


def _atom_row(path, value):
    row, edge = value
    return {
        "relative_path": path,
        "atom_id": row["id"],
        "exact_ref": row["_exact_ref"],
        "status_group": row["status_group"],
        "parsed": canonical_row(row),
        "body": row["_content_bytes"],
        "containment": canonical(edge),
    }


def _replace_paths(connection, table, current, previous):
    if previous is None:
        connection.execute(f"DELETE FROM {table}")
        return iter(current)
    changed = [
        path
        for path in previous.keys() | current.keys()
        if previous.get(path) != current.get(path)
    ]
    for batch in batched(changed, _BATCH_ROWS):
        connection.execute(
            f"DELETE FROM {table} WHERE relative_path IN (SELECT unnest(?::VARCHAR[]))",
            [list(batch)],
        )
    return (path for path in changed if path in current)


def stage_atoms(
    connection, capture, selection, *, model_sha256, previous=None
):
    """Write facts and their scope receipt in the caller's transaction."""
    for statement in _SCHEMA:
        connection.execute(statement)

    carriers = _carriers(capture, selection.root)
    parsed = _parsed(capture)
    previous_carriers = (
        _carriers(previous, selection.root) if previous is not None else None
    )
    previous_parsed = _parsed(previous) if previous is not None else None
    paths = _replace_paths(
        connection, "src.atom_carriers", carriers, previous_carriers
    )
    _write(connection, _CARRIER, (carriers[path] for path in paths))
    paths = _replace_paths(connection, "stg.atoms", parsed, previous_parsed)
    _write(
        connection, _ATOM, (_atom_row(path, parsed[path]) for path in paths)
    )

    issues = capture.ingestion_issues
    if previous is None or previous.ingestion_issues != issues:
        connection.execute("DELETE FROM ops.ingestion_issues_atoms")
        _write(
            connection,
            _ISSUE,
            (
                {"ordinal": ordinal, **issue}
                for ordinal, issue in enumerate(issues)
            ),
        )

    connection.execute(
        _GENERATION,
        [
            str(uuid4()),
            selection.manifest_sha256,
            model_sha256,
            "full" if previous is None else "incremental",
            len(carriers),
            len(parsed),
            len(issues),
        ],
    )
