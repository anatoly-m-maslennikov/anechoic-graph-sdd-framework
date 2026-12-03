"""Set up the C59-owned rename store fixture."""

from contextlib import contextmanager
from unittest.mock import Mock

import duckdb
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.formal_rebuild_store import (
    create_formal_rebuild_store,
    publish_formal_result,
    stage_formal_inputs,
)

STRUCTURE = "structure_refresh", "C14"


@contextmanager
def transaction(connection):
    connection.execute("BEGIN")
    try:
        yield
    except BaseException:
        connection.execute("ROLLBACK")
        raise
    else:
        connection.execute("COMMIT")


def stage(connection, inputs, *, project="first", basis="1"):
    with transaction(connection):
        stage_formal_inputs(connection, project, basis, inputs)
        connection.execute(
            "INSERT INTO ontology.applicable_model VALUES (?, ?, ?, 'model') "
            "ON CONFLICT (instance_id) DO NOTHING",
            [project, "bootstrap", project],
        )
        connection.execute(
            "INSERT OR REPLACE INTO ops.source_generations VALUES ('atoms', ?, 'model', ?, ['.'], [])",
            [project, basis],
        )


def pending(connection, project="first"):
    return [
        Mock(
            project=project,
            rebuilder=rebuilder,
            scope=scope,
            digest=digest,
            basis=(source, catalog),
        )
        for project, rebuilder, scope, digest, source, catalog in connection.execute(
            "SELECT * FROM int.pending_formal_rebuilds WHERE project = ?",
            [project],
        ).fetchall()
    ]


def publish(connection, job, output, *, realization_generation=None):
    def write_output(reader):
        reader.execute(
            "INSERT OR REPLACE INTO fixture_output VALUES (?, ?, ?, ?)",
            [job.project, job.rebuilder, job.scope, output],
        )
        return "0" * 64

    with transaction(connection):
        return publish_formal_result(
            connection,
            job,
            write_output,
            realization_generation=realization_generation,
        )


def open_database(path):
    return duckdb.connect(str(path), config={"threads": 1})


def database(tmp_path):
    path = tmp_path / "fixture.duckdb"
    with open_database(path) as connection:
        connection.execute("CREATE SCHEMA ontology")
        connection.execute("CREATE SCHEMA ops")
        connection.execute("CREATE SCHEMA src")
        connection.execute(
            "CREATE TABLE src.atom_carriers (relative_path VARCHAR)"
        )
        connection.execute("""
            CREATE TABLE ontology.applicable_model (
                instance_id VARCHAR PRIMARY KEY, id VARCHAR, manifest_sha256 VARCHAR,
                model_sha256 VARCHAR)
            """)
        connection.execute("""
            CREATE TABLE ops.source_generations (
                scope VARCHAR, manifest_sha256 VARCHAR, model_sha256 VARCHAR,
                generation VARCHAR, coverage VARCHAR[], deferred VARCHAR[],
                PRIMARY KEY (scope, manifest_sha256))
            """)
        connection.execute("""
            CREATE TABLE ops.realization_source_generation (
                scope VARCHAR PRIMARY KEY, generation VARCHAR, instance_id VARCHAR,
                manifest_sha256 VARCHAR, model_sha256 VARCHAR, complete VARCHAR[],
                incomplete VARCHAR[])
            """)
        create_formal_rebuild_store(connection)
        connection.execute("""
            CREATE TABLE fixture_output (project VARCHAR, rebuilder VARCHAR,
                scope VARCHAR, value VARCHAR, PRIMARY KEY (project, rebuilder, scope))
            """)
    return path
