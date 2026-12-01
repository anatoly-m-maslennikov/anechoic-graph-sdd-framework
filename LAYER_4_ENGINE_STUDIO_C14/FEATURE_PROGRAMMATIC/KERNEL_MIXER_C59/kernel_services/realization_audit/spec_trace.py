"""Publish binding rows in the caller's transaction."""


def replace_native_traces(connection, rows):
    """Replace the native binding snapshot within the caller's transaction."""
    connection.execute("CREATE SCHEMA IF NOT EXISTS int")
    connection.execute(
        "CREATE TABLE IF NOT EXISTS int.spec_bind_entries "
        "(owner_path VARCHAR, sidecar_path VARCHAR, entry_kind VARCHAR, "
        "atom_id VARCHAR, version INTEGER)"
    )
    connection.execute("DELETE FROM int.spec_bind_entries")
    if rows:
        connection.executemany(
            "INSERT INTO int.spec_bind_entries VALUES (?, ?, ?, ?, ?)",
            rows,
        )

    connection.execute(
        "CREATE OR REPLACE VIEW main.implementation_rmedo AS "
        "SELECT * FROM int.spec_bind_entries"
    )


def remove_native_traces(connection):
    connection.execute("DROP VIEW IF EXISTS main.implementation_rmedo")
    connection.execute("DROP TABLE IF EXISTS int.spec_bind_entries")
