"""Build the fixed owner catalog from the Active DDL Atoms for an image or test fixture."""

from dataclasses import replace
import re

import yaml

from . import CREATE, OWNED_TABLES, Declaration, OwnerCatalog

DEPENDENCY_FIRST = {"anechoic_loader.stg_ops_load_attempts"}
IDENTITY = re.compile(r'SchemaIdentity := ⟨"(C\d+)", "([a-z_]+\.[a-z_]+)"⟩')


def extract(path, component):
    _, header, body = path.read_text(encoding="utf-8").split("---\n", 2)
    data = yaml.safe_load(header)
    if data["state"]["status"] != "active" or data.get("container", {}).get("component") != component:
        return None
    identity = IDENTITY.search(body)
    block = re.search(r"^## Formal DDL\n\s*```sql\n(.*?)\n```\s*$", body, re.M | re.S)
    if not identity or not block or identity[1] != component:
        raise ValueError(f"Invalid DDL identity for {path}")
    name, sql = identity[2], block[1]
    if name not in OWNED_TABLES[component]:
        return None
    target = CREATE.match(sql)
    if not target or target[1] != name:
        raise ValueError(f"DDL targets the wrong table: {path}")
    revision = f'{data["atom_id"]}@{data["state"]["version"]}'
    return Declaration(revision, component, name, sql, "")


def reflected(catalog):
    import duckdb

    with duckdb.connect(":memory:") as database:
        for schema in sorted({row.name.split(".")[0] for row in catalog.declarations}):
            database.execute(f"CREATE SCHEMA {schema}")
        for row in catalog.declarations:
            parsed = database.extract_statements(row.sql)
            if len(parsed) != 1 or parsed[0].type != duckdb.StatementType.CREATE:
                raise ValueError(f"Expected a single CREATE for {row.atom_revision}")
            database.execute(row.sql)
        parts = database.execute("SELECT schema_name || '.' || table_name, sql FROM duckdb_tables() "
                                 "WHERE database_name = current_database()").fetchall()
    definitions = dict(parts)
    return replace(catalog, declarations=tuple(replace(row, reflection=definitions[row.name])
                                                for row in catalog.declarations))


def owner_catalog(beta_atoms_root, owner):
    if owner not in OWNED_TABLES:
        raise ValueError(f"Component {owner} has no Stage 1 fixed catalog")
    rows = [row for path in beta_atoms_root.rglob("*-SWE-TABLE_DDL--*.md")
            if not {"09_archived", "01_draft", "02_ready"}.intersection(path.relative_to(beta_atoms_root).parts)
            if (row := extract(path, owner)) is not None]
    rows.sort(key=lambda row: (row.name not in DEPENDENCY_FIRST, row.name))
    catalog = reflected(OwnerCatalog(owner, tuple(rows)))
    catalog.verify(catalog.basis)
    return catalog
