"""Commit the Project Atom source scope with its projection."""

from itertools import batched
from pathlib import Path
from uuid import uuid4

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.source_row__pub import (
    canonical,
    canonical_row,
)

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.native_capture_types import (
    AtomDiscoveryError,
)

from .lifecycle_catalog import publish_status_authority_view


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
    "ALTER TABLE stg.atoms ADD COLUMN IF NOT EXISTS admitted BOOLEAN DEFAULT true",
    "ALTER TABLE ops.source_generations ADD COLUMN IF NOT EXISTS coverage VARCHAR[]",
    "ALTER TABLE ops.source_generations ADD COLUMN IF NOT EXISTS deferred VARCHAR[]",
    "ALTER TABLE ops.ingestion_issues_atoms ADD COLUMN IF NOT EXISTS attempted BOOLEAN DEFAULT false",
    "ALTER TABLE ops.ingestion_issues_atoms ADD COLUMN IF NOT EXISTS stage VARCHAR",
    """
    CREATE TABLE IF NOT EXISTS ops.runtime_diagnostics (
        operation VARCHAR PRIMARY KEY, code VARCHAR NOT NULL,
        message VARCHAR NOT NULL, observed_at TIMESTAMPTZ NOT NULL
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
    (relative_path, atom_id, exact_ref, status_group, parsed, body, containment, admitted)
SELECT row.relative_path, row.atom_id, row.exact_ref, row.status_group,
    row.parsed, row.body, row.containment, row.admitted
FROM unnest(?::STRUCT(relative_path VARCHAR, atom_id VARCHAR, exact_ref VARCHAR,
    status_group VARCHAR, parsed JSON, body BLOB, containment JSON, admitted BOOLEAN)[]) AS rows(row)
"""
_ISSUE = """
INSERT INTO ops.ingestion_issues_atoms
    (ordinal, relative_path, code, message, atom_ref, related_paths, stage)
SELECT row.ordinal, row.relative_path, row.code, row.message, row.atom_ref,
    row.related_paths, row.stage
FROM unnest(?::STRUCT(ordinal BIGINT, relative_path VARCHAR, code VARCHAR,
    message VARCHAR, atom_ref VARCHAR, related_paths VARCHAR[], stage VARCHAR)[]) AS rows(row)
WHERE NOT EXISTS (
    SELECT 1 FROM ops.ingestion_issues_atoms AS active
    WHERE NOT active.attempted AND active.code = row.code
      AND active.relative_path IS NOT DISTINCT FROM row.relative_path
      AND (active.stage = row.stage OR active.stage IS NULL)
)
"""
_GENERATION = """
INSERT OR REPLACE INTO ops.source_generations
    (scope, generation, manifest_sha256, model_sha256, capture_mode,
     carrier_count, parsed_count, issue_count, coverage, deferred)
VALUES (?, ?::UUID, ?, ?, ?, ?, ?, ?, ?, ?)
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
    read_errors = {
        issue["relative_path"]: issue["message"]
        for issue in capture.ingestion_issues
        if issue["code"] == "read_error"
    }
    return {
        path: {
            "relative_path": path,
            "sha256": capture.carrier_hashes.get(path),
            "observed_version": versions.get(path),
            "classified_template": capture.classified_templates.get(path),
            "read_error": read_errors.get(path),
        }
        for path in versions.keys()
        | capture.carrier_hashes.keys()
        | capture.errors.keys()
    }


def _parsed(capture):
    return {
        row["source_path"]: (row, edge, True)
        for row, edge in zip(capture.atoms, capture.containment, strict=True)
    } | {
        path: (row, edge, False)
        for path, (row, edge) in capture.rejected_duplicates.items()
    }


def _atom_row(path, value):
    row, edge, admitted = value
    return {
        "relative_path": path,
        "atom_id": row["id"],
        "exact_ref": row["_exact_ref"],
        "status_group": row["status_group"],
        "parsed": canonical_row(row),
        "body": row["_content_bytes"],
        "containment": canonical(edge),
        "admitted": admitted,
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
    connection,
    capture,
    selection,
    *,
    model_sha256,
    previous=None,
    coverage=(),
    generation=None,
    archive=False,
    pending_archives=(),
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

    unreadable = [
        path for path, row in carriers.items() if row["read_error"] is not None
    ]
    deferred = capture.deferred_archives
    issue_count = _stage_atom_issues(connection, capture, unreadable, deferred)
    mode = (
        "foreground"
        if deferred is not None
        else "archive"
        if archive and previous is not None
        else "full"
        if previous is None
        else "incremental"
    )
    paths = sorted(map(str, coverage)) if previous is not None else ["."]
    identity = [
        str(generation or uuid4()),
        selection.manifest_sha256,
        model_sha256,
    ]
    connection.execute(
        _GENERATION,
        [
            "atoms",
            *identity,
            mode,
            len(carriers),
            len(parsed),
            issue_count,
            paths,
            list(deferred or pending_archives),
        ],
    )
    if deferred is not None:
        connection.execute(
            "DELETE FROM ops.source_generations WHERE scope = 'atoms_archive'"
        )
    live, archived = _scope_coverage(
        paths, carriers, previous_carriers, archive
    )
    if live:
        _scope_receipt(
            connection,
            "atoms_foreground",
            identity,
            mode,
            False,
            live,
            list(deferred or pending_archives),
        )
    if archived and deferred is None:
        _scope_receipt(
            connection, "atoms_archive", identity, mode, True, archived, []
        )
    if previous is None:
        publish_status_authority_view(connection)
    _clear_atom_failures(connection, previous, deferred, paths, unreadable)
    connection.execute(
        "DELETE FROM ops.runtime_diagnostics WHERE operation = 'atom_publication'"
    )


def _stage_atom_issues(connection, capture, unreadable, deferred):
    """Replace observed issues while keeping issues for uninspected carriers."""
    connection.execute(
        """
        DELETE FROM ops.ingestion_issues_atoms AS issue
        WHERE NOT attempted
          AND (code = 'read_error' OR NOT list_contains(?::VARCHAR[], coalesce(relative_path, '.')))
          AND NOT EXISTS (
              SELECT 1 FROM unnest(?::VARCHAR[]) AS paths(path)
              WHERE starts_with(issue.relative_path, path || '/')
          )
        """,
        [unreadable, list(deferred or ())],
    )
    start = connection.execute(
        "SELECT coalesce(max(ordinal), -1) + 1 FROM ops.ingestion_issues_atoms "
        "WHERE NOT attempted"
    ).fetchone()[0]
    issues = list(_active_atom_issues(capture.ingestion_issues))
    _write(
        connection,
        _ISSUE,
        (
            issue | {"ordinal": ordinal, "stage": _issue_stage(issue["code"])}
            for ordinal, issue in enumerate(issues, start)
        ),
    )
    connection.execute(
        """
        INSERT INTO ops.ingestion_issues_atoms
            (ordinal, relative_path, code, message, atom_ref, related_paths, stage)
        SELECT ? + row_number() OVER (ORDER BY relative_path, filename, observed),
            CASE WHEN relative_path = '.' THEN filename
                ELSE relative_path || '/' || filename END,
            issue_category, diagnostic, reference, []::VARCHAR[], 'validation'
        FROM main.atom_schema_issues AS finding
        WHERE issue_category = 'undeclared_relation'
          AND NOT EXISTS (
              SELECT 1 FROM ops.ingestion_issues_atoms AS active
              WHERE NOT active.attempted AND active.code = finding.issue_category
                AND active.relative_path = CASE WHEN finding.relative_path = '.'
                    THEN finding.filename ELSE finding.relative_path || '/' || finding.filename END
                AND active.message = finding.diagnostic
          )
        """,
        [start + len(issues)],
    )
    connection.execute(
        """
        DELETE FROM ops.ingestion_issues_atoms AS failed
        USING ops.ingestion_issues_atoms AS admitted
        WHERE failed.attempted AND NOT admitted.attempted
            AND admitted.relative_path IS NOT DISTINCT FROM failed.relative_path
            AND admitted.code = failed.code
            AND (admitted.stage = failed.stage OR failed.stage IS NULL)
        """
    )
    return connection.execute(
        "SELECT count(*) FROM ops.ingestion_issues_atoms WHERE NOT attempted"
    ).fetchone()[0]


def _scope_coverage(paths, current, previous, archive):
    if previous is None:
        return paths, paths
    if archive:
        return [], paths
    archived_paths = {
        path
        for path in current.keys() | previous.keys()
        if "09_archived" in Path(path).parts
    }
    foreground = [
        path for path in paths if "09_archived" not in Path(path).parts
    ]
    archived = [
        path
        for path in paths
        if "09_archived" in Path(path).parts
        or any(old.startswith(path + "/") for old in archived_paths)
    ]
    return foreground, archived


def _clear_atom_failures(connection, previous, deferred, paths, unreadable):
    """Clear a failed check only when a successful scan covers its input."""
    full = previous is None and not deferred
    foreground = not full and deferred is not None
    connection.execute(
        """
        DELETE FROM ops.ingestion_issues_atoms AS issue
        WHERE attempted AND NOT list_contains(?::VARCHAR[], coalesce(relative_path, '.'))
          AND (? OR (? AND NOT list_contains(string_split(relative_path, '/'), '09_archived'))
            OR EXISTS (
                SELECT 1 FROM unnest(?::VARCHAR[]) AS paths(path)
                WHERE issue.relative_path = path
                    OR starts_with(issue.relative_path, path || '/')
            ))
        """,
        [unreadable, full, foreground, [] if foreground else paths],
    )


def _scope_receipt(
    connection, scope, identity, mode, archive, coverage, deferred
):
    counts = []
    for table in (
        "src.atom_carriers",
        "stg.atoms",
        "ops.ingestion_issues_atoms",
    ):
        attempted = " AND NOT attempted" if table.startswith("ops.") else ""
        counts.append(
            connection.execute(
                f"SELECT count(*) FROM {table} WHERE "
                "list_contains(string_split(relative_path, '/'), '09_archived') = ?"
                + attempted,
                [archive],
            ).fetchone()[0]
        )
    connection.execute(
        _GENERATION, [scope, *identity, mode, *counts, coverage, deferred]
    )


def record_atom_failure(connection, capture, error):
    """Preserve failed-attempt evidence outside the admitted generation."""
    connection.execute("BEGIN TRANSACTION")
    try:
        for statement in _SCHEMA:
            connection.execute(statement)
        issues = [] if capture is None else list(capture.ingestion_issues)
        if (path := getattr(error, "source_path", None)) is not None:
            issues.append(
                {
                    "relative_path": path,
                    "code": (
                        "discovery_error"
                        if isinstance(error, AtomDiscoveryError)
                        else "invalid_relation"
                    ),
                    "message": str(error),
                    "atom_ref": None,
                    "related_paths": [],
                }
            )
        for issue in _active_atom_issues(issues):
            _replace_failed_issue(connection, issue)
        if path is None:
            connection.execute(
                "INSERT OR REPLACE INTO ops.runtime_diagnostics "
                "VALUES ('atom_publication', ?, ?, current_timestamp)",
                [type(error).__name__, str(error)],
            )
        connection.execute("COMMIT")
    except BaseException:
        connection.execute("ROLLBACK")
        raise


def _active_atom_issues(issues):
    return {
        (issue["relative_path"] or ".", issue["code"]): issue
        for issue in issues
    }.values()


def _replace_failed_issue(connection, issue):
    path, code = issue["relative_path"] or ".", issue["code"]
    stage = _issue_stage(code)
    previous = connection.execute(
        """
        DELETE FROM ops.ingestion_issues_atoms
        WHERE coalesce(relative_path, '.') = ? AND code = ?
            AND (stage = ? OR stage IS NULL)
        RETURNING ordinal, attempted
        """,
        [path, code, stage],
    ).fetchall()
    ordinal, attempted = min(
        previous, key=lambda row: (bool(row[1]), row[0]), default=(None, True)
    )
    connection.execute(
        """
        INSERT INTO ops.ingestion_issues_atoms
            (ordinal, relative_path, code, message, atom_ref, related_paths, stage, attempted)
        SELECT coalesce(?, least(coalesce(min(ordinal), 0), 0) - 1),
            ?, ?, ?, ?, ?, ?, ?
        FROM ops.ingestion_issues_atoms
        """,
        [
            ordinal,
            path,
            code,
            issue["message"],
            issue["atom_ref"],
            issue["related_paths"],
            stage,
            bool(attempted),
        ],
    )


def _issue_stage(code):
    return {
        "discovery_error": "discovery",
        "read_error": "read",
        "parse_error": "parse",
        "duplicate_revision": "admission",
        "duplicate_current": "admission",
    }.get(code, "validation")
