"""Publish boundaries and findings with the Realization snapshot."""

_FINDING_TABLES = (
    "boundary_declarations",
    "code_access_findings",
    "state_effect_findings",
)
BOUNDARY_TABLES = (*_FINDING_TABLES, "call_sites")


def replace_boundaries(connection, data, *, call_sites=None):
    """Replace boundary evidence in the caller's transaction."""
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
    for table, rows in zip(_FINDING_TABLES, data, strict=True):
        _replace_rows(connection, table, rows)
    if call_sites is None:
        connection.execute("DROP TABLE IF EXISTS main.call_sites")
        return
    connection.execute(
        "CREATE TABLE IF NOT EXISTS main.call_sites ("
        "occurrence_key VARCHAR PRIMARY KEY, source_key VARCHAR NOT NULL, "
        "target_key VARCHAR, relative_path VARCHAR NOT NULL, "
        'line BIGINT NOT NULL, "column" BIGINT NOT NULL, '
        "written_target VARCHAR NOT NULL, transport VARCHAR NOT NULL, "
        "resolution_status VARCHAR NOT NULL, caller_component VARCHAR, "
        "caller_runtime VARCHAR, provider_component VARCHAR, "
        "provider_runtime VARCHAR, interface_name VARCHAR)"
    )
    _replace_rows(connection, "call_sites", call_sites)


def _replace_rows(connection, table, rows):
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
