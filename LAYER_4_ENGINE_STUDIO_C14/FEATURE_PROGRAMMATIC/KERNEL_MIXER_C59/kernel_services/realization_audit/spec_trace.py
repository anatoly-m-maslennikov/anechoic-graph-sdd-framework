"""Publish binding rows in the caller's transaction."""


def replace_native_traces(connection, rows):
    """Replace the native binding snapshot within the caller's transaction."""
    connection.execute(
        "CREATE TABLE IF NOT EXISTS main.implementation_rmedo "
        "(owner_path VARCHAR, sidecar_path VARCHAR, entry_kind VARCHAR, "
        "atom_id VARCHAR, version INTEGER)"
    )
    connection.execute("DELETE FROM main.implementation_rmedo")
    if rows:
        connection.executemany(
            "INSERT INTO main.implementation_rmedo VALUES (?, ?, ?, ?, ?)",
            rows,
        )


def remove_native_traces(connection):
    connection.execute("DROP TABLE IF EXISTS main.implementation_rmedo")
