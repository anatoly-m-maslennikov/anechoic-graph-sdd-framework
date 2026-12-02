"""Project-local formal inputs and applied hashes for the DB Watcher."""

_SCHEMA = (
    "CREATE SCHEMA IF NOT EXISTS int",
    "CREATE SCHEMA IF NOT EXISTS ops",
    """
    CREATE TABLE IF NOT EXISTS int.formal_rebuild_inputs (
        project VARCHAR, rebuilder VARCHAR, scope VARCHAR, payload VARCHAR,
        PRIMARY KEY (project, rebuilder, scope),
        CHECK (rebuilder IN ('model_build', 'structure_refresh'))
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS ops.formal_rebuild_applied (
        project VARCHAR, rebuilder VARCHAR, scope VARCHAR, digest VARCHAR NOT NULL,
        PRIMARY KEY (project, rebuilder, scope)
    )
    """,
    """
    CREATE VIEW IF NOT EXISTS int.formal_model_hashes AS
    SELECT project, rebuilder, scope, sha256(payload) AS digest
    FROM int.formal_rebuild_inputs WHERE rebuilder = 'model_build'
    """,
    """
    CREATE VIEW IF NOT EXISTS int.formal_structure_hashes AS
    SELECT project, rebuilder, scope, sha256(payload) AS digest
    FROM int.formal_rebuild_inputs WHERE rebuilder = 'structure_refresh'
    """,
)

PENDING_SQL = """
    SELECT f.rebuilder, f.scope, f.digest
    FROM (
        SELECT * FROM int.formal_model_hashes
        UNION ALL
        SELECT * FROM int.formal_structure_hashes
    ) f
    LEFT JOIN ops.formal_rebuild_applied a USING (project, rebuilder, scope)
    WHERE f.project = ? AND f.digest IS DISTINCT FROM a.digest
    ORDER BY f.rebuilder, f.scope
"""


def create_formal_rebuild_store(connection):
    for statement in _SCHEMA:
        connection.execute(statement)


def stage_formal_inputs(connection, project, inputs):
    """Stage one admitted comparison set in its owner's transaction.

    An explicit NULL payload proves removal. An omitted scope is uninspected
    and its applied hash remains unchanged.
    """
    connection.execute(
        "DELETE FROM int.formal_rebuild_inputs WHERE project = ?", [project]
    )
    rows = [(project, *entry) for entry in inputs]
    if rows:
        connection.executemany(
            "INSERT INTO int.formal_rebuild_inputs VALUES (?, ?, ?, ?)", rows
        )


def publish_formal_result(connection, job, read_current, publish_output):
    """Join the Project owner's guarded writer transaction.

    Read the pending job and its committed basis on this same connection.
    The output publisher confirms admission. The caller rolls back if
    either publication or the marker fails.
    """
    if read_current(connection, job.project, job.rebuilder, job.scope) != job:
        return False
    if publish_output(connection) is not True:
        raise ValueError("Formal rebuild output was not admitted")
    key = [job.project, job.rebuilder, job.scope]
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
            "INSERT OR REPLACE INTO ops.formal_rebuild_applied VALUES (?, ?, ?, ?)",
            [*key, job.digest],
        )
    return True
