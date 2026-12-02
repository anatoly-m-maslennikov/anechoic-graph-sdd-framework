"""Store Atom domain fields and the legacy carrier lookup separately."""

import hashlib

from ...graph_store import quote_identifier


CARRIER_FIELDS = ("relative_path", "filename", "reference", "hash")
_CARRIER_KEY_SQL = "sha256(relative_path || chr(0) || filename)"


def carrier_key(path: str, filename: str) -> str:
    return hashlib.sha256(f"{path}\0{filename}".encode()).hexdigest()


def create_atom_tables(connection, fields, domain_ddl):
    connection.execute("CREATE SCHEMA IF NOT EXISTS int")
    connection.execute("CREATE SCHEMA IF NOT EXISTS mrt")
    connection.execute(
        "CREATE TABLE int.atom_projection_carriers "
        "(carrier_key VARCHAR PRIMARY KEY, relative_path VARCHAR NOT NULL, "
        "filename VARCHAR NOT NULL, reference VARCHAR, hash VARCHAR NOT NULL, "
        "UNIQUE (relative_path, filename))"
    )
    connection.execute(
        "CREATE TABLE mrt.atoms (carrier_key VARCHAR PRIMARY KEY, "
        f"{', '.join(domain_ddl)})"
    )
    _create_atom_views(connection, fields)


def _create_atom_views(connection, fields):
    legacy = ", ".join(
        f"{'c' if field in CARRIER_FIELDS else 'a'}.{quote_identifier(field)}"
        for field in fields
    )
    connection.execute(
        f"CREATE VIEW main.atoms AS SELECT {legacy} "
        "FROM mrt.atoms a JOIN int.atom_projection_carriers c USING (carrier_key)"
    )
    connection.execute(
        "CREATE VIEW mrt.tickets AS SELECT a.* FROM mrt.atoms a "
        "JOIN int.atom_projection_carriers c USING (carrier_key) "
        "WHERE regexp_full_match(c.reference, "
        "'[A-Z][A-Z0-9]*-T-[0-9]+(@[0-9]+(-draft)?)?')"
    )


def _legacy_atom_fields(connection):
    return connection.execute(
        "SELECT column_name, data_type, is_nullable FROM information_schema.columns "
        "WHERE table_catalog = current_database() AND table_schema = 'main' "
        "AND table_name = 'atoms' ORDER BY ordinal_position"
    ).fetchall()


def migrate_atom_roles(connection):
    """Move a retained legacy Atom table without changing its visible rows."""
    legacy = connection.execute(
        "SELECT 1 FROM information_schema.tables "
        "WHERE table_catalog = current_database() AND table_schema = 'main' "
        "AND table_name = 'atoms' AND table_type = 'BASE TABLE'"
    ).fetchone()
    if not legacy:
        return
    columns = _legacy_atom_fields(connection)
    fields = [name for name, _, _ in columns]
    if not set(CARRIER_FIELDS) <= set(fields):
        return
    domain = [
        (n, kind, nullable)
        for n, kind, nullable in columns
        if n not in CARRIER_FIELDS
    ]
    ddl = [
        f"{quote_identifier(n)} {kind}"
        + (" NOT NULL" if nullable == "NO" else "")
        for n, kind, nullable in domain
    ]
    connection.execute("ALTER TABLE main.atoms RENAME TO atoms_before_roles")
    create_atom_tables(connection, fields, ddl)
    connection.execute(
        "INSERT INTO int.atom_projection_carriers SELECT "
        f"{_CARRIER_KEY_SQL}, relative_path, filename, reference, hash "
        "FROM main.atoms_before_roles"
    )
    values = ", ".join(quote_identifier(name) for name, _, _ in domain)
    connection.execute(
        f"INSERT INTO mrt.atoms SELECT {_CARRIER_KEY_SQL}, {values} "
        "FROM main.atoms_before_roles"
    )
    connection.execute("DROP TABLE main.atoms_before_roles")


def drop_atom_roles(connection):
    atom = connection.execute(
        "SELECT table_type FROM information_schema.tables "
        "WHERE table_catalog = current_database() AND table_schema = 'main' "
        "AND table_name = 'atoms'"
    ).fetchone()
    if atom:
        kind = "VIEW" if atom[0] == "VIEW" else "TABLE"
        connection.execute(f"DROP {kind} main.atoms")
    connection.execute("DROP VIEW IF EXISTS mrt.tickets")
    connection.execute("DROP TABLE IF EXISTS mrt.atoms")
    connection.execute("DROP TABLE IF EXISTS int.atom_projection_carriers")
    connection.execute("DROP TABLE IF EXISTS ops.atom_projection_checkpoint")
