"""Build the fixed owner catalog from the Active DDL Atoms for an image or test fixture."""

import re
from dataclasses import replace

import yaml

from .schema_setup__shared import (
    CANON_LABELS,
    CANON_TABLES,
    CANON_VIEWS,
    CREATE,
    CREATE_VIEW,
    OWNED_TABLES,
    Declaration,
    OwnerCatalog,
)

REFLECTION_SCHEMAS = {
    "anechoic_loader": "CREATE SCHEMA anechoic_loader",
    "atom_processor": "CREATE SCHEMA atom_processor",
    "canon": "CREATE SCHEMA canon",
}

VIEW_INPUTS = {
    "C213": {},
    "C214": {"C213": {"canon.mrt_model"}},
    "C215": {
        "C213": {"canon.mrt_model"},
        "C214": {"canon.mrt_project", "canon.mrt_endpoints"},
    },
}

DEPENDENCY_FIRST = {"anechoic_loader.stg_ops_load_attempts"} | {
    f"canon.ops_{label}_attempts" for label in CANON_LABELS.values()
}
IDENTITY = re.compile(r'SchemaIdentity := ⟨"(C\d+)", "([a-z_]+\.[a-z_]+)"⟩')


def extract(path, component, required, *, view=False):
    _, header, body = path.read_text(encoding="utf-8").split("---\n", 2)
    data = yaml.safe_load(header)
    if (
        data["state"]["status"] != "active"
        or data.get("container", {}).get("component") != component
    ):
        return None
    identity = IDENTITY.search(body)
    block = re.search(
        r"^## Formal DDL\n\s*```sql\n(.*?)\n```\s*$",
        body,
        re.MULTILINE | re.DOTALL,
    )
    if not identity or not block or identity[1] != component:
        raise ValueError(f"Invalid DDL identity for {path}")
    name, sql = identity[2], block[1]
    if name not in required:
        return None
    target = (CREATE_VIEW if view else CREATE).match(sql)
    if not target or target[1] != name:
        raise ValueError(f"DDL targets the wrong object: {path}")
    revision = f"{data['atom_id']}@{data['state']['version']}"
    return Declaration(revision, component, name, sql, "")


def reflected(catalog, dependencies=()):
    import duckdb

    definitions = (
        *dependencies,
        *catalog.declarations,
        *catalog.view_declarations,
    )
    with duckdb.connect(":memory:") as database:
        for schema in sorted({row.name.split(".")[0] for row in definitions}):
            database.execute(REFLECTION_SCHEMAS[schema])
        for row in definitions:
            parsed = database.extract_statements(row.sql)
            if (
                len(parsed) != 1
                or parsed[0].type != duckdb.StatementType.CREATE
            ):
                raise ValueError(
                    f"Expected a single CREATE for {row.atom_revision}"
                )
            database.execute(row.sql)
        tables = dict(
            database.execute(
                "SELECT schema_name || '.' || table_name, sql FROM duckdb_tables() "
                "WHERE database_name = current_database()"
            ).fetchall()
        )
        views = dict(
            database.execute(
                "SELECT schema_name || '.' || view_name, sql FROM duckdb_views() "
                "WHERE database_name = current_database()"
            ).fetchall()
        )
    return replace(
        catalog,
        declarations=tuple(
            replace(row, reflection=tables[row.name])
            for row in catalog.declarations
        ),
        view_declarations=tuple(
            replace(row, reflection=views[row.name])
            for row in catalog.view_declarations
        ),
    )


def active_ddl(root, owner, required, *, view=False):
    template = "VIEW_DDL" if view else "TABLE_DDL"
    rows = [
        row
        for path in root.rglob(f"*-SWE-{template}--*.md")
        if not {"09_archived", "01_draft", "02_ready"}.intersection(
            path.relative_to(root).parts
        )
        if (row := extract(path, owner, required, view=view)) is not None
    ]
    return tuple(
        sorted(
            rows, key=lambda row: (row.name not in DEPENDENCY_FIRST, row.name)
        )
    )


def reflect_views(root, catalog, views):
    dependencies = tuple(
        row
        for owner, required in VIEW_INPUTS[catalog.owner].items()
        for row in active_ddl(root, owner, required)
    )
    candidate = reflected(
        replace(catalog, view_declarations=tuple(views), include_views=True),
        dependencies,
    )
    candidate.verify(candidate.basis)
    return candidate


def owner_catalog(
    studio_atoms_root, owner, *, regular_canon=False, include_views=False
):
    required = (CANON_TABLES if regular_canon else OWNED_TABLES).get(owner)
    if required is None or (
        include_views and (not regular_canon or owner not in CANON_VIEWS)
    ):
        raise ValueError(
            f"Component {owner} has no fixed catalog for this mode"
        )
    catalog = OwnerCatalog(
        owner, active_ddl(studio_atoms_root, owner, required), regular_canon
    )
    if include_views:
        views = active_ddl(
            studio_atoms_root, owner, CANON_VIEWS[owner], view=True
        )
        return reflect_views(studio_atoms_root, catalog, views)
    catalog = reflected(catalog)
    catalog.verify(catalog.basis)
    return catalog
