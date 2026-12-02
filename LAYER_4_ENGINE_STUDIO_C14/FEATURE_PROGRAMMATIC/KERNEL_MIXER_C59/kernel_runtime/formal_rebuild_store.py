"""Project-local formal inputs and applied hashes for the DB Watcher."""

_SCHEMA = (
    "CREATE SCHEMA IF NOT EXISTS int",
    "CREATE SCHEMA IF NOT EXISTS ops",
    """
    CREATE TABLE IF NOT EXISTS int.formal_rebuild_inputs (
        project VARCHAR, rebuilder VARCHAR, scope VARCHAR, payload VARCHAR,
        source_generation VARCHAR NOT NULL,
        PRIMARY KEY (project, rebuilder, scope),
        CHECK (rebuilder IN ('model_build', 'structure_refresh'))
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ops.formal_rebuild_applied (
        project VARCHAR, rebuilder VARCHAR, scope VARCHAR, digest VARCHAR NOT NULL,
        catalog_generation VARCHAR NOT NULL,
        PRIMARY KEY (project, rebuilder, scope)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ops.formal_publication_receipts (
        project VARCHAR, rebuilder VARCHAR, scope VARCHAR, digest VARCHAR,
        source_generation VARCHAR NOT NULL, prior_catalog_generation VARCHAR NOT NULL,
        catalog_generation VARCHAR NOT NULL,
        PRIMARY KEY (project, rebuilder, scope)
    )
    """,
    """
    ALTER TABLE ops.formal_publication_receipts
    ADD COLUMN IF NOT EXISTS candidate_sha256 VARCHAR
    """,
    """
    CREATE TABLE IF NOT EXISTS ops.formal_component_renames (
        project VARCHAR, scope VARCHAR, digest VARCHAR NOT NULL,
        source VARCHAR NOT NULL, destination VARCHAR NOT NULL, witness VARCHAR NOT NULL,
        requires_realization BOOLEAN NOT NULL, realization_paths VARCHAR[] NOT NULL,
        pre_move_generation VARCHAR NOT NULL,
        PRIMARY KEY (project, scope)
    )
    """,
    """
    CREATE VIEW IF NOT EXISTS int.formal_model_hashes AS
    SELECT project, rebuilder, scope, source_generation, sha256(payload) AS digest
    FROM int.formal_rebuild_inputs WHERE rebuilder = 'model_build'
    """,
    """
    CREATE VIEW IF NOT EXISTS int.formal_structure_hashes AS
    SELECT project, rebuilder, scope, source_generation, sha256(payload) AS digest
    FROM int.formal_rebuild_inputs WHERE rebuilder = 'structure_refresh'
    """,
    """
    CREATE TABLE IF NOT EXISTS ops.formal_manifest_sources (
         project VARCHAR PRIMARY KEY, source_generation VARCHAR NOT NULL,
         manifest_sha256 VARCHAR NOT NULL
    )
    """,
    """
    CREATE VIEW IF NOT EXISTS int.formal_committed_basis AS
    SELECT a.instance_id, s.generation::VARCHAR AS source_generation,
           a.id AS catalog_generation, s.manifest_sha256
    FROM ontology.applicable_model a
    JOIN ops.source_generations s
      ON s.scope = 'atoms' AND s.model_sha256 = a.model_sha256
    LEFT JOIN ops.formal_manifest_sources m ON m.project = a.instance_id
      AND m.source_generation = s.generation::VARCHAR
      AND m.manifest_sha256 = s.manifest_sha256
    WHERE s.manifest_sha256 = a.manifest_sha256 OR m.project IS NOT NULL
    """,
    """
    CREATE VIEW IF NOT EXISTS int.pending_formal_rebuilds AS
    SELECT f.project, f.rebuilder, f.scope, f.digest, f.source_generation,
           admitted.catalog_generation
    FROM (
        SELECT * FROM int.formal_model_hashes
        UNION ALL
        SELECT * FROM int.formal_structure_hashes
    ) f
    JOIN int.formal_committed_basis admitted ON admitted.instance_id = f.project
         AND admitted.source_generation = f.source_generation
    LEFT JOIN ops.formal_rebuild_applied a ON a.project = f.project
        AND a.rebuilder = f.rebuilder AND a.scope = f.scope
    WHERE f.digest IS DISTINCT FROM a.digest
       OR (f.digest IS NOT NULL AND a.catalog_generation IS DISTINCT FROM admitted.catalog_generation)
    """,
)


def create_formal_rebuild_store(connection):
    for statement in _SCHEMA:
        connection.execute(statement)


def create_formal_source_view(connection):
    connection.execute("""
        CREATE VIEW IF NOT EXISTS int.formal_committed_specs AS
        SELECT a.instance_id, a.source_generation,
               a.catalog_generation, row.relative_path, row.exact_ref,
               json_extract(row.parsed, '$.header_json')::VARCHAR AS metadata,
               decode(row.body) AS body, file.sha256
        FROM stg.atoms row
        JOIN src.atom_carriers file USING (relative_path)
        CROSS JOIN int.formal_committed_basis a
        WHERE row.admitted AND row.status_group = 'Current'
          AND (contains(row.atom_id, '-S-') OR contains(row.atom_id, '-C-'))
          AND file.sha256 IS NOT NULL
    """)


def record_formal_manifest_source(connection, selection):
    """Bind a capture of a newer Project Manifest while its old catalog remains readable."""
    connection.execute(
        """
        INSERT OR REPLACE INTO ops.formal_manifest_sources
        SELECT ?, generation::VARCHAR, manifest_sha256
        FROM ops.source_generations WHERE scope = 'atoms' AND manifest_sha256 = ?
        """,
        [selection.instance_id, selection.manifest_sha256],
    )


def stage_formal_inputs(connection, project, source_generation, inputs):
    """Stage one admitted comparison set in its owner's transaction.

    An explicit NULL payload proves removal. An omitted scope is uninspected
    and its applied hash remains unchanged.
    """
    connection.execute(
        "DELETE FROM int.formal_rebuild_inputs WHERE project = ?", [project]
    )
    rows = [(project, *entry, source_generation) for entry in inputs]
    if rows:
        connection.executemany(
            "INSERT INTO int.formal_rebuild_inputs VALUES (?, ?, ?, ?, ?)",
            rows,
        )


def _catalog_generation(connection, project):
    rows = connection.execute(
        "SELECT id FROM ontology.applicable_model WHERE instance_id = ?",
        [project],
    ).fetchmany(2)
    if len(rows) != 1 or not rows[0][0]:
        raise ValueError(
            "Formal rebuild requires one admitted lifecycle catalog"
        )
    return rows[0][0]


def _pending(connection, job):
    key = [job.project, job.rebuilder, job.scope]
    pending = connection.execute(
        """
        SELECT digest, source_generation, catalog_generation
        FROM int.pending_formal_rebuilds
        WHERE project = ? AND rebuilder = ? AND scope = ?
        """,
        key,
    ).fetchmany(2)
    return pending == [(job.digest, *job.basis)]


def read_formal_rename(connection, project, scope):
    return connection.execute(
        """SELECT digest, source, destination, witness, requires_realization,
                  realization_paths, pre_move_generation
        FROM ops.formal_component_renames WHERE project = ? AND scope = ?""",
        [project, scope],
    ).fetchone()


def remember_formal_rename(connection, job, plan):
    """Retain the folder witness in the Project writer before any file effect."""
    if (
        job.rebuilder != "structure_refresh"
        or job.digest is None
        or (job.project, job.scope) != (plan.project, plan.component_id)
        or not _pending(connection, job)
    ):
        return False
    pinned = (
        job.digest,
        plan.source.as_posix(),
        plan.destination.as_posix(),
        plan.witness,
        plan.requires_realization,
        [path.as_posix() for path in plan.realization_paths],
    )
    existing = read_formal_rename(connection, job.project, job.scope)
    if existing is not None:
        if existing[:-1] != pinned:
            raise ValueError("A different Component rename is already pending")
        return True
    connection.execute(
        "INSERT INTO ops.formal_component_renames VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [job.project, job.scope, *pinned, job.basis[0]],
    )
    return True


def _pending_structure_peers(connection, job):
    return connection.execute(
        """
        SELECT p.scope, p.digest FROM int.pending_formal_rebuilds p
        WHERE p.project = ? AND p.source_generation = ? AND p.catalog_generation = ?
          AND p.rebuilder = 'structure_refresh'
          AND NOT EXISTS (
              SELECT 1 FROM ops.formal_component_renames r
              WHERE r.project = p.project AND r.scope = p.scope
          )
    """,
        [job.project, *job.basis],
    ).fetchall()


def _write_applied(connection, key, digest, generation):
    if digest is None:
        connection.execute(
            "DELETE FROM ops.formal_rebuild_applied WHERE project = ? AND rebuilder = ? AND scope = ?",
            key,
        )
    else:
        connection.execute(
            "INSERT OR REPLACE INTO ops.formal_rebuild_applied VALUES (?, ?, ?, ?, ?)",
            [*key, digest, generation],
        )


def publish_formal_result(
    connection,
    job,
    publish_output,
    *,
    realization_generation=None,
    include_structure=False,
):
    """Join the owner's guarded transaction for output and applied state."""
    if not _pending(connection, job):
        return False
    prior_generation = job.basis[1]
    rename = (
        read_formal_rename(connection, job.project, job.scope)
        if job.rebuilder == "structure_refresh"
        else None
    )
    if rename is not None and not _rename_ready(
        connection, job, rename, realization_generation
    ):
        return False
    key = [job.project, job.rebuilder, job.scope]
    peers = (
        _pending_structure_peers(connection, job) if include_structure else ()
    )
    candidate_sha256 = publish_output(connection)
    if candidate_sha256 is None:
        raise ValueError("Formal rebuild output was not admitted")
    generation = _catalog_generation(connection, job.project)
    if generation != prior_generation:
        connection.execute(
            "UPDATE ops.formal_rebuild_applied SET catalog_generation = ? "
            "WHERE project = ? AND catalog_generation = ?",
            [generation, job.project, prior_generation],
        )
    for scope, digest in peers:
        _write_applied(
            connection,
            [job.project, "structure_refresh", scope],
            digest,
            generation,
        )
    _write_applied(connection, key, job.digest, generation)
    connection.execute(
        "INSERT OR REPLACE INTO ops.formal_publication_receipts VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [*key, job.digest, *job.basis, generation, candidate_sha256],
    )
    if rename is not None:
        connection.execute(
            "DELETE FROM ops.formal_component_renames WHERE project = ? AND scope = ?",
            [job.project, job.scope],
        )
    return True


def _covers(scope, path):
    return scope == "." or path == scope or path.startswith(scope + "/")


def _rename_ready(connection, job, rename, realization_generation):
    (
        digest,
        source,
        destination,
        _,
        requires_realization,
        realization_paths,
        pre_move,
    ) = rename
    if digest != job.digest or pre_move == job.basis[0]:
        return False
    rows = connection.execute(
        """
        SELECT g.coverage, g.deferred
        FROM ops.source_generations g JOIN int.formal_committed_basis a
          ON a.source_generation = g.generation::VARCHAR
        WHERE g.scope = 'atoms' AND a.source_generation = ? AND a.instance_id = ?
        """,
        [job.basis[0], job.project],
    ).fetchmany(2)
    if len(rows) != 1:
        return False
    paths = source, destination
    if not _complete_paths(paths, *rows[0]):
        return False
    if connection.execute(
        """
        SELECT 1 FROM src.atom_carriers
        WHERE relative_path = ? OR starts_with(relative_path, ?)
        LIMIT 1
        """,
        [source, source + "/"],
    ).fetchone():
        return False
    return not requires_realization or _restaged_realization(
        connection, job, realization_generation, (*paths, *realization_paths)
    )


def _restaged_realization(connection, job, generation, paths):
    if not generation:
        return False
    rows = connection.execute(
        """
        SELECT r.generation::VARCHAR, r.complete, r.incomplete
        FROM ops.realization_source_generation r
        JOIN ontology.applicable_model a ON r.instance_id = a.instance_id
             AND r.manifest_sha256 = a.manifest_sha256 AND r.model_sha256 = a.model_sha256
        WHERE r.scope = 'realization' AND a.instance_id = ? AND a.id = ?
        """,
        [job.project, job.basis[1]],
    ).fetchmany(2)
    if len(rows) != 1 or rows[0][0] != generation:
        return False
    _, complete, incomplete = rows[0]
    return _complete_paths(paths, complete, incomplete)


def _complete_paths(paths, complete, incomplete):
    return all(
        any(_covers(scope, path) for scope in (complete or ()))
        and not any(
            _covers(scope, path) or _covers(path, scope)
            for scope in (incomplete or ())
        )
        for path in paths
    )
