"""Persist typed Realization capture evidence in the Project transaction."""

from dataclasses import asdict
from datetime import datetime, timezone
from itertools import batched
from pathlib import PurePosixPath
import re
from uuid import uuid4

from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    SOURCE_RECORDS,
)

_DIGEST = re.compile(r"[0-9a-f]{64}")


def _initialize(connection):
    for schema in ("src", "stg", "ops"):
        connection.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
    connection.execute("""
        CREATE TABLE IF NOT EXISTS src.realization_sources (
            relative_path VARCHAR PRIMARY KEY, sha256 VARCHAR, signature VARCHAR NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS stg.realization_files (
            relative_path VARCHAR PRIMARY KEY, language VARCHAR NOT NULL,
            status VARCHAR NOT NULL, error_message VARCHAR,
            imports STRUCT(module VARCHAR, name VARCHAR, level INTEGER, line INTEGER,
                "column" INTEGER, type_only BOOLEAN, previous_image BOOLEAN)[] NOT NULL,
            forwarded STRUCT(source VARCHAR, name VARCHAR, line INTEGER, "column" INTEGER)[] NOT NULL,
            named_uses STRUCT(name VARCHAR, line INTEGER, "column" INTEGER)[] NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS stg.realization_bindings (
            relative_path VARCHAR PRIMARY KEY, owner_path VARCHAR NOT NULL,
            signature VARCHAR NOT NULL, sha256 VARCHAR, status VARCHAR NOT NULL,
            pins STRUCT(section VARCHAR, atom_id VARCHAR, version INTEGER)[] NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS ops.realization_binding_generation (
            scope VARCHAR PRIMARY KEY, generation UUID NOT NULL,
            instance_id VARCHAR NOT NULL, manifest_sha256 VARCHAR NOT NULL,
            model_sha256 VARCHAR, coverage VARCHAR[] NOT NULL,
            binding_count BIGINT NOT NULL, hashes_complete BOOLEAN NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS ops.ingestion_issues_realization (
            relative_path VARCHAR NOT NULL, stage VARCHAR NOT NULL,
            code VARCHAR NOT NULL, diagnostic VARCHAR NOT NULL,
            attempted BOOLEAN NOT NULL,
            PRIMARY KEY (relative_path, stage, code, diagnostic, attempted)
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS ops.realization_source_generation (
            scope VARCHAR PRIMARY KEY, generation UUID NOT NULL,
            instance_id VARCHAR NOT NULL, manifest_sha256 VARCHAR NOT NULL, model_sha256 VARCHAR,
            capture_mode VARCHAR NOT NULL, complete VARCHAR[] NOT NULL,
            incomplete VARCHAR[] NOT NULL, replaced VARCHAR[] NOT NULL,
            reused VARCHAR[] NOT NULL, removed VARCHAR[] NOT NULL,
            source_count BIGINT NOT NULL, hashes_complete BOOLEAN NOT NULL,
            issue_count BIGINT NOT NULL, observed_at TIMESTAMPTZ NOT NULL
        )
    """)


def _available(connection):
    return connection.execute("""
        SELECT EXISTS (SELECT 1 FROM information_schema.tables
                       WHERE table_schema = 'src' AND table_name = 'realization_sources')
    """).fetchone()[0]


def hashes(connection):
    if not _available(connection):
        return {}
    return {
        path: {"signature": signature, "sha256": digest}
        for path, signature, digest in connection.execute(
            "SELECT relative_path, signature, sha256 FROM src.realization_sources "
            "WHERE sha256 IS NOT NULL"
        ).fetchall()
    }


def sources(connection):
    if (
        not _available(connection)
        or not connection.execute(
            "SELECT 1 FROM ops.realization_source_generation WHERE scope = 'realization'"
        ).fetchone()
    ):
        return None
    return SOURCE_RECORDS.validate_python(
        {
            path: {
                "signature": signature,
                "language": language,
                "status": status,
                "error_message": error,
                "imports": imports,
                "forwarded": [tuple(item.values()) for item in forwarded],
                "named_uses": [tuple(item.values()) for item in uses],
            }
            for path, signature, language, status, error, imports, forwarded, uses in connection.execute("""
            SELECT relative_path, signature, language, status, error_message,
                   imports, forwarded, named_uses
            FROM src.realization_sources JOIN stg.realization_files USING (relative_path)
            ORDER BY relative_path
        """).fetchall()
        },
        strict=False,
    )


def _path(path, prefix=False):
    if (
        not isinstance(path, str)
        or not path
        or "\\" in path
        or PurePosixPath(path).is_absolute()
        or ".." in PurePosixPath(path).parts
        or PurePosixPath(path).as_posix() != path
        or (path == "." and not prefix)
    ):
        raise ValueError("Invalid Project-relative Realization path")
    return path


def _within(path, scope):
    return scope == "." or path == scope or path.startswith(scope + "/")


def _coverage(evidence):
    coverage = evidence["coverage"]
    complete = [_path(path, prefix=True) for path in coverage["complete"]]
    incomplete = [_path(path, prefix=True) for path in coverage["incomplete"]]
    return complete, incomplete


def unpack(previous, evidence):
    if evidence["mode"] not in ("full", "addressed"):
        raise ValueError("Invalid Realization capture mode")
    complete, incomplete = _coverage(evidence)
    actions = evidence["actions"]
    replaced, reused, removed = (
        {_path(path) for path in actions[name]}
        for name in ("replaced", "reused", "removed")
    )
    if replaced & reused or removed & (replaced | reused):
        raise ValueError("Conflicting Realization capture actions")
    evidence_rows = evidence["sources"]
    merged = SOURCE_RECORDS.validate_python(
        {_path(path): row["source"] for path, row in evidence_rows.items()},
        strict=False,
    )
    absent = previous.keys() - merged.keys()
    unauthorized = {
        path
        for path in absent - removed
        if not any(_within(path, prefix) for prefix in complete)
        or any(_within(path, prefix) for prefix in incomplete)
    }
    if unauthorized or (set(merged) & removed):
        raise ValueError("Realization capture cannot establish source absence")
    digests = {}
    for path, row in evidence_rows.items():
        digest = row["sha256"]
        if digest is not None:
            if (
                not isinstance(digest, str)
                or _DIGEST.fullmatch(digest) is None
            ):
                raise ValueError("Invalid Realization source digest")
            digests[path] = digest
    return merged, digests


def _named_rows(fields, rows):
    return [dict(zip(fields, row, strict=True)) for row in rows]


def _file(path, source):
    return (
        path,
        source.language,
        source.status,
        source.error_message,
        list(map(asdict, source.imports)),
        _named_rows(("source", "name", "line", "column"), source.forwarded),
        _named_rows(("name", "line", "column"), source.named_uses),
    )


def _write_rows(connection, sql, rows):
    for batch in batched(rows, 256):
        connection.executemany(sql, batch)


def _write_files(connection, current, previous, digests):
    old_hashes = hashes(connection)
    changed = {
        path
        for path in previous.keys() | current.keys()
        if previous.get(path) != current.get(path)
        or old_hashes.get(path, {}).get("sha256") != digests.get(path)
    }
    for table in ("src.realization_sources", "stg.realization_files"):
        for batch in batched(changed, 256):
            connection.execute(
                f"DELETE FROM {table} WHERE relative_path IN (SELECT unnest(?::VARCHAR[]))",
                [list(batch)],
            )
    paths = sorted(changed & current.keys())
    _write_rows(
        connection,
        "INSERT INTO src.realization_sources VALUES (?, ?, ?)",
        ((path, digests.get(path), current[path].signature) for path in paths),
    )
    _write_rows(
        connection,
        "INSERT INTO stg.realization_files VALUES (?, ?, ?, ?, ?, ?, ?)",
        (_file(path, current[path]) for path in paths),
    )


def _issues(connection, failures, attempted):
    active = {
        (_path(row["path"], prefix=True), row["stage"], row["code"]): row[
            "diagnostic"
        ]
        for row in failures
    }
    for key, diagnostic in active.items():
        previous = connection.execute(
            """
            DELETE FROM ops.ingestion_issues_realization
            WHERE relative_path = ? AND stage = ? AND code = ?
            RETURNING attempted
            """,
            list(key),
        ).fetchall()
        connection.execute(
            "INSERT INTO ops.ingestion_issues_realization VALUES (?, ?, ?, ?, ?)",
            [*key, diagnostic, attempted and all(row[0] for row in previous)],
        )


def record_failure(connection, evidence):
    _initialize(connection)
    _issues(connection, evidence["failures"], True)


def publish(connection, context, current, digests, evidence):
    generation, instance_id, manifest, model = context
    before = sources(connection)
    _initialize(connection)
    _write_files(
        connection, current, before if before is not None else {}, digests
    )
    complete, incomplete = _coverage(evidence)
    connection.execute(
        """
        DELETE FROM ops.ingestion_issues_realization issue
        WHERE (
            EXISTS (SELECT 1 FROM unnest(?::VARCHAR[]) AS paths(path)
                    WHERE path = '.' OR issue.relative_path = path
                          OR starts_with(issue.relative_path, path || '/'))
            AND NOT EXISTS (SELECT 1 FROM unnest(?::VARCHAR[]) AS paths(path)
                            WHERE path = '.' OR issue.relative_path = path
                                  OR starts_with(issue.relative_path, path || '/'))
        ) OR list_contains(?::VARCHAR[], issue.relative_path)
    """,
        [complete, incomplete, evidence["actions"]["removed"]],
    )
    _issues(connection, evidence["failures"], False)
    issue_count = connection.execute(
        "SELECT count(*) FROM ops.ingestion_issues_realization WHERE NOT attempted"
    ).fetchone()[0]
    connection.execute(
        """
        INSERT OR REPLACE INTO ops.realization_source_generation VALUES
            ('realization', ?::UUID, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        [
            str(generation or uuid4()),
            instance_id,
            manifest,
            model,
            evidence["mode"],
            complete,
            incomplete,
            *(
                evidence["actions"][name]
                for name in ("replaced", "reused", "removed")
            ),
            len(current),
            len(digests) == len(current),
            issue_count,
            datetime.now(timezone.utc),
        ],
    )


def publish_bindings(
    connection, context, bindings, *, examined=None, failures=()
):
    generation, instance_id, manifest, model = context
    _initialize(connection)
    if examined is None:
        coverage = ["."]
        connection.execute("DELETE FROM stg.realization_bindings")
    else:
        coverage = sorted({_path(path) for path in examined})
        if set(bindings) - set(coverage):
            raise ValueError("Realization binding was not examined")
        connection.execute(
            "DELETE FROM stg.realization_bindings WHERE relative_path IN "
            "(SELECT unnest(?::VARCHAR[]))",
            [coverage],
        )
        connection.execute(
            "DELETE FROM ops.ingestion_issues_realization WHERE "
            "relative_path IN (SELECT unnest(?::VARCHAR[]))",
            [coverage],
        )
        _issues(connection, failures, False)
    _write_rows(
        connection,
        "INSERT INTO stg.realization_bindings VALUES (?, ?, ?, ?, ?, ?)",
        (_binding(path, row) for path, row in sorted(bindings.items())),
    )
    count, complete = connection.execute(
        "SELECT count(*), count(*) = count(sha256) FROM stg.realization_bindings"
    ).fetchone()
    connection.execute(
        "INSERT OR REPLACE INTO ops.realization_binding_generation VALUES "
        "('realization_bindings', ?::UUID, ?, ?, ?, ?, ?, ?)",
        [
            str(generation or uuid4()),
            instance_id,
            manifest,
            model,
            coverage,
            count,
            complete,
        ],
    )


def _binding(path, row):
    digest = row["sha256"]
    status = row["status"]
    if (
        digest is not None
        and (not isinstance(digest, str) or _DIGEST.fullmatch(digest) is None)
    ) or status not in {"valid", "empty", "invalid"}:
        raise ValueError("Invalid Realization binding evidence")
    return (
        _path(path),
        _path(row["owner"], prefix=True),
        row["signature"],
        digest,
        status,
        _named_rows(("section", "atom_id", "version"), row["pins"]),
    )
