"""Publish boundaries and findings with the Realization snapshot."""

_FINDING_ROLES = {
    "boundary_declarations": "mrt.boundary_declarations",
    "code_access_findings": "int.code_access_findings",
    "state_effect_findings": "int.state_effect_findings",
}
BOUNDARY_TABLES = (*_FINDING_ROLES, "call_sites")


def replace_boundaries(connection, data, *, call_sites=None):
    """Replace boundary evidence in the caller's transaction."""
    connection.execute("CREATE SCHEMA IF NOT EXISTS mrt")
    connection.execute("CREATE SCHEMA IF NOT EXISTS int")
    connection.execute(
        "CREATE TABLE IF NOT EXISTS mrt.boundary_declarations "
        "(owner_kind VARCHAR NOT NULL, owner_id VARCHAR NOT NULL, node_key "
        "VARCHAR, "
        "parent_id VARCHAR, relative_path VARCHAR, spec_ref VARCHAR NOT "
        "NULL, layer BIGINT, "
        "code JSON, state JSON, io JSON)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS int.code_access_findings "
        "(source_key VARCHAR NOT NULL, relative_path VARCHAR NOT NULL, "
        "line BIGINT, "
        '"column" BIGINT, written_specifier VARCHAR NOT NULL, status '
        "VARCHAR NOT NULL, reason VARCHAR NOT NULL)"
    )
    connection.execute(
        "CREATE TABLE IF NOT EXISTS int.state_effect_findings "
        "(source_key VARCHAR, relative_path VARCHAR, language VARCHAR, "
        "action VARCHAR, "
        "line BIGINT, input JSON, status VARCHAR, dead_end BOOLEAN, events "
        "JSON, "
        "violations JSON, detail VARCHAR)"
    )
    legacy = _legacy_types(connection)
    for (alias, table), rows in zip(_FINDING_ROLES.items(), data, strict=True):
        if legacy.get(alias) == "BASE TABLE":
            connection.execute(f"DROP TABLE main.{alias}")
        if rows is None:
            if alias != "state_effect_findings":
                raise ValueError("Only state findings may be pending")
            connection.execute(f"DROP VIEW IF EXISTS main.{alias}")
            _replace_rows(
                connection,
                table,
                [
                    (
                        None,
                        None,
                        None,
                        None,
                        None,
                        None,
                        "pending",
                        False,
                        "[]",
                        "[]",
                        "State analysis pending",
                    )
                ],
            )
            continue
        connection.execute(
            f"CREATE OR REPLACE VIEW main.{alias} AS SELECT * FROM {table}"
        )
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
    _replace_rows(connection, "main.call_sites", call_sites)


def publish_state(connection, rows):
    connection.execute(
        "CREATE TABLE IF NOT EXISTS int.state_effect_findings "
        "(source_key VARCHAR, relative_path VARCHAR, language VARCHAR, "
        "action VARCHAR, line BIGINT, input JSON, status VARCHAR, "
        "dead_end BOOLEAN, events JSON, violations JSON, detail VARCHAR)"
    )
    _replace_rows(connection, "int.state_effect_findings", rows)
    connection.execute(
        "CREATE OR REPLACE VIEW main.state_effect_findings AS "
        "SELECT * FROM int.state_effect_findings"
    )


def _replace_rows(connection, table, rows):
    connection.execute(f"DELETE FROM {table}")
    if rows:
        columns = [list(column) for column in zip(*rows, strict=True)]
        operands = ", ".join("unnest(?)" for _ in columns)
        connection.execute(f"INSERT INTO {table} SELECT {operands}", columns)


def _legacy_types(connection):
    return dict(
        connection.execute(
            "SELECT table_name, table_type FROM information_schema.tables "
            "WHERE table_catalog = current_database() AND table_schema = 'main'"
        ).fetchall()
    )


def remove_boundaries(connection):
    """Remove the realization projection in the caller's transaction."""
    legacy = _legacy_types(connection)
    for alias, table in _FINDING_ROLES.items():
        if alias in legacy:
            kind = "VIEW" if legacy[alias] == "VIEW" else "TABLE"
            connection.execute(f"DROP {kind} main.{alias}")
        connection.execute(f"DROP TABLE IF EXISTS {table}")
    connection.execute("DROP TABLE IF EXISTS main.call_sites")
