"""Publish boundaries and findings with the Realization snapshot."""


BOUNDARY_TABLES = (
    "boundary_declarations",
    "code_access_findings",
    "state_effect_findings",
)


def replace_boundaries(connection, data):
    """Replace both tables in the caller's transaction."""
    connection.execute(
        "CREATE TABLE IF NOT EXISTS main.boundary_declarations "
        "(owner_kind VARCHAR NOT NULL, owner_id VARCHAR NOT NULL, node_key "
        "VARCHAR, "
        "parent_id VARCHAR, relative_path VARCHAR, spec_ref VARCHAR NOT "
        "NULL, layer BIGINT, "
        "code JSON, state JSON, io JSON)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS main.code_access_findings "
        "(source_key VARCHAR NOT NULL, relative_path VARCHAR NOT NULL, "
        "line BIGINT, "
        '"column" BIGINT, written_specifier VARCHAR NOT NULL, status '
        "VARCHAR NOT NULL, reason VARCHAR NOT NULL)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS main.state_effect_findings "
        "(source_key VARCHAR, relative_path VARCHAR, language VARCHAR, "
        "action VARCHAR, "
        "line BIGINT, input JSON, status VARCHAR, dead_end BOOLEAN, events "
        "JSON, "
        "violations JSON, detail VARCHAR)"
    )
    for table, rows in zip(BOUNDARY_TABLES, data, strict=True):
        connection.execute(f"DELETE FROM main.{table}")
        if rows:
            columns = [list(column) for column in zip(*rows, strict=True)]
            operands = ", ".join("unnest(?)" for _ in columns)
            connection.execute(
                f"INSERT INTO main.{table} SELECT {operands}", columns
            )


def remove_boundaries(connection):
    """Remove the realization projection in the caller's transaction."""
    for table in BOUNDARY_TABLES:
        connection.execute(f"DROP TABLE IF EXISTS main.{table}")
