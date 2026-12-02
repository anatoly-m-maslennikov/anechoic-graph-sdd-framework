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
    CREATE VIEW IF NOT EXISTS int.pending_formal_rebuilds AS
    SELECT f.project, f.rebuilder, f.scope, f.digest, f.source_generation,
           admitted.id AS catalog_generation
    FROM (
        SELECT * FROM int.formal_model_hashes
        UNION ALL
        SELECT * FROM int.formal_structure_hashes
    ) f
    JOIN ontology.applicable_model admitted ON admitted.instance_id = f.project
    JOIN ops.source_generations source ON source.scope = 'atoms'
         AND source.manifest_sha256 = admitted.manifest_sha256
         AND source.model_sha256 = admitted.model_sha256
         AND source.generation::VARCHAR = f.source_generation
    LEFT JOIN ops.formal_rebuild_applied a ON a.project = f.project
        AND a.rebuilder = f.rebuilder AND a.scope = f.scope
    WHERE f.digest IS DISTINCT FROM a.digest
       OR (f.digest IS NOT NULL AND a.catalog_generation IS DISTINCT FROM admitted.id)
    """,
)


def create_formal_rebuild_store(connection):
    for statement in _SCHEMA:
        connection.execute(statement)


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


def publish_formal_result(connection, job, publish_output):
    """Join the Project owner's guarded writer transaction.

    Read the pending job and its committed basis on this same connection.
    The output publisher confirms admission. The caller rolls back if
    either publication or the marker fails.
    """
    key = [job.project, job.rebuilder, job.scope]
    pending = connection.execute(
        """
        SELECT digest, source_generation, catalog_generation
        FROM int.pending_formal_rebuilds
        WHERE project = ? AND rebuilder = ? AND scope = ?
        """,
        key,
    ).fetchmany(2)
    if pending != [(job.digest, *job.basis)]:
        return False
    _, _, prior_generation = pending[0]
    if publish_output(connection) is not True:
        raise ValueError("Formal rebuild output was not admitted")
    generation = _catalog_generation(connection, job.project)
    if generation != prior_generation:
        connection.execute(
            "UPDATE ops.formal_rebuild_applied SET catalog_generation = ? "
            "WHERE project = ? AND catalog_generation = ?",
            [generation, job.project, prior_generation],
        )
    if job.digest is None:
        connection.execute(
            """
            DELETE FROM ops.formal_rebuild_applied
            WHERE project = ? AND rebuilder = ? AND scope = ?
            """,
            key,
        )
    else:
        connection.execute(
            "INSERT OR REPLACE INTO ops.formal_rebuild_applied VALUES (?, ?, ?, ?, ?)",
            [*key, job.digest, generation],
        )
    return True
