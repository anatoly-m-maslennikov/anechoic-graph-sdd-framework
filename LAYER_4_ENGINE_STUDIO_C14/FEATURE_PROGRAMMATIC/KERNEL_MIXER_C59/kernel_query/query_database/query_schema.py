"""Expose the current public SQL table shapes for Workbench autocomplete."""

from __future__ import annotations

from typing import Any

from ...graph_store import quote_identifier
from ...header_columns import HeaderSchema
from ...audit_tables import TABLES as AUDIT_TABLES
from ...archive_catalog import ARCHIVE_ROLE_MAX, ARCHIVE_VERSION_MAX
from .boundary_tables import BOUNDARY_TABLES


PROJECTION_ROLES = {
    "main.components": "mrt.components",
    "main.component_seeds": "mrt.component_seeds",
    "main.component_metrics": "biz.component_metrics",
    "main.package_audit": "int.package_audit",
    "main.implementation_rmedo": "int.spec_bind_entries",
    "internal.native_exact_refs": "int.atom_reference_lookup",
    "internal.native_frontier": "ops.atom_projection_checkpoint",
    "main.archive_version_max": "int.archive_version_max",
    "main.archive_role_max": "int.archive_role_max",
}
PUBLIC_ROLES = {
    "mrt.components",
    "mrt.component_seeds",
    "biz.component_metrics",
    "mrt.packages",
    "mrt.atom_graph_relations",
    "mrt.realization_edges",
    "mrt.boundary_declarations",
    "mrt.issues_packages",
    "mrt.issues_realization",
    "mrt.atom_references",
    "mrt.atoms",
    "mrt.tickets",
    "mrt.project_structure",
    "mrt.issues_atoms",
    "ops.change_log",
    "ops.live_runs",
    "ops.query_log",
    "ops.runtime_observations",
}
_PUBLIC_ROLE_ALIASES = {
    "main.relations",
    "main.atoms",
    "main.import_edges",
    "main.boundary_declarations",
    "main.code_access_findings",
    "main.state_effect_findings",
    "main.module_imports",
    "main.import_nodes",
    "main.test_edges",
    "main.tested_by_edges",
    "main.import_read_issues",
    "main.native_references",
    "main.atom_duplicate_revision_issues",
    "main.change_log",
    "main.live_runs",
    "main.query_log",
    "main.runtime_diagnostics",
    *PROJECTION_ROLES,
}


def migrate_retained_roles(connection: Any) -> None:
    """Retarget old derived projection objects before a source refresh."""
    existing = dict(
        connection.execute(
            "SELECT table_schema || '.' || table_name, table_type "
            "FROM information_schema.tables "
            "WHERE table_catalog = current_database() "
            "AND table_schema IN ('main', 'internal', 'int', 'mrt')"
        ).fetchall()
    )
    legacy = [
        name for name in PROJECTION_ROLES if existing.get(name) == "BASE TABLE"
    ]
    graph = (
        "internal.reference" in existing
        and "main.relations" in existing
        and "mrt.atom_graph_relations" not in existing
    )
    references = (
        "internal.native_exact_refs" in existing
        and "main.native_references" in existing
        and "mrt.atom_references" not in existing
    )
    if not (legacy or graph or references):
        return
    connection.begin()
    try:
        for name in legacy:
            target = PROJECTION_ROLES[name]
            schema = target.split(".", 1)[0]
            connection.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
            connection.execute(
                f"CREATE TABLE {target} AS SELECT * FROM {name}"
            )
            connection.execute(f"DROP TABLE {name}")
            connection.execute(f"CREATE VIEW {name} AS SELECT * FROM {target}")
        connection.execute("CREATE SCHEMA IF NOT EXISTS mrt")
        if "main.package_audit" in legacy:
            connection.execute(
                "CREATE VIEW mrt.packages AS "
                "SELECT package_key, relative_path FROM int.package_audit"
            )
        if graph:
            connection.execute(
                "CREATE VIEW mrt.atom_graph_relations AS SELECT * FROM main.relations"
            )
        if references:
            connection.execute(
                "CREATE VIEW mrt.atom_references AS "
                "SELECT reference, stable_ref, exact_ref FROM main.native_references"
            )
        connection.commit()
    except Exception:
        connection.rollback()
        raise


def _table_names():
    return (
        "atoms",
        "scope_units",
        "relations",
        "change_log",
        "query_log",
        "live_runs",
        "runtime_diagnostics",
        "implementation_objects",
        "implementation_rmedo",
        "import_nodes",
        "module_imports",
        "import_edges",
        "package_imports",
        "package_external_imports",
        "test_edges",
        "tested_by_edges",
        "import_read_issues",
        ARCHIVE_VERSION_MAX,
        ARCHIVE_ROLE_MAX,
        "atom_version_max",
        *AUDIT_TABLES,
        "native_references",
        "components",
        "component_seeds",
        "component_metrics",
        "package_audit",
        *BOUNDARY_TABLES,
    )


def public_schema(
    connection: Any, header_schema: HeaderSchema
) -> dict[str, dict[str, list[dict[str, Any]]]]:
    tables: dict[str, list[dict[str, Any]]] = {}
    names = [("main", name) for name in _table_names()]
    names.extend(name.split(".", 1) for name in sorted(PUBLIC_ROLES))
    for schema, name in names:
        rows = connection.execute(
            "SELECT column_name, data_type FROM information_schema.columns "
            "WHERE table_catalog = current_database() "
            "AND table_schema = ? "
            "AND table_name = ? ORDER BY ordinal_position",
            [schema, name],
        ).fetchall()
        if rows:
            qualified = f"{schema}.{name}"
            if qualified in _PUBLIC_ROLE_ALIASES | PUBLIC_ROLES:
                # Some DuckDB views expose placeholders until bound.
                rows = [
                    (column, kind)
                    for column, kind, *_ in connection.execute(
                        f"DESCRIBE SELECT * FROM {schema}.{name}"
                    ).fetchall()
                ]
            key = name if schema == "main" else f"{schema}.{name}"
            tables[key] = [
                {"name": column, "type": data_type}
                for column, data_type in rows
            ]
    for name in header_schema.status_names:
        values = [
            value[0]
            for value in connection.execute(
                f"SELECT DISTINCT {quote_identifier(name)} FROM main.atoms "
                f"WHERE {quote_identifier(name)} IS NOT NULL "
                f"ORDER BY {quote_identifier(name)}"
            ).fetchall()
        ]
        if values:
            next(
                column for column in tables["atoms"] if column["name"] == name
            )["values"] = values
    return {"tables": tables}
