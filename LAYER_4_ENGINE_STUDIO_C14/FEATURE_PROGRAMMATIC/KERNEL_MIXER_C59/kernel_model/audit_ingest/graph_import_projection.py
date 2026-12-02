"""Add available import and test projections to the property graph."""

from typing import Any


def add_import_projection(
    connection: Any, vertices: list[str], edges: list[str]
) -> None:
    if connection.execute(
        "SELECT count(*) FROM information_schema.tables "
        "WHERE table_catalog = current_database() "
        "AND table_schema = 'main' AND table_name = 'import_nodes'"
    ).fetchone()[0]:
        migrated = connection.execute(
            "SELECT 1 FROM information_schema.tables "
            "WHERE table_catalog = current_database() "
            "AND table_schema = 'int' AND table_name = 'realization_nodes'"
        ).fetchone()
        nodes = "int.realization_nodes" if migrated else "main.import_nodes"
        imports = "int.realization_edges" if migrated else "main.import_edges"
        vertices.append(f"{nodes} LABEL ImportNode")
        edges.append(
            f"{imports} SOURCE KEY(source_key) "
            f"REFERENCES {nodes}(node_key) "
            "DESTINATION KEY(target_key) "
            f"REFERENCES {nodes}(node_key) LABEL Imports"
        )
        _add_test_edges(connection, edges, nodes)


def _add_test_edges(connection, edges, nodes):
    if connection.execute(
        "SELECT count(*) FROM information_schema.tables "
        "WHERE table_catalog = current_database() "
        "AND table_schema = 'realization_internal' "
        "AND table_name = 'package_tests'"
    ).fetchone()[0]:
        for table, label in (
            ("package_tests", "TESTS"),
            ("package_tested_by", "IS_TESTED_BY"),
        ):
            edges.append(
                f"realization_internal.{table} SOURCE KEY(source_key) "
                f"REFERENCES {nodes}(node_key) "
                "DESTINATION KEY(target_key) "
                f"REFERENCES {nodes}(node_key) LABEL {label}"
            )
        edges.extend(
            (
                "realization_internal.component_tests SOURCE KEY(source_key) "
                f"REFERENCES {nodes}(node_key) "
                "DESTINATION KEY(target_kind, target_key) "
                "REFERENCES internal.reference(kind, ref) "
                "LABEL TESTS_COMPONENT",
                "realization_internal.component_tested_by "
                "SOURCE KEY(source_kind, source_key) "
                "REFERENCES internal.reference(kind, ref) "
                "DESTINATION KEY(target_key) "
                f"REFERENCES {nodes}(node_key) "
                "LABEL COMPONENT_IS_TESTED_BY",
            )
        )
    else:
        _add_legacy_test_edges(connection, edges, nodes)


def _add_legacy_test_edges(connection, edges, nodes):
    for table, label in (
        ("test_edges", "TESTS"),
        ("tested_by_edges", "IS_TESTED_BY"),
    ):
        if connection.execute(
            "SELECT count(*) FROM information_schema.tables "
            "WHERE table_catalog = current_database() "
            "AND table_schema = 'main' AND table_name = ?",
            [table],
        ).fetchone()[0]:
            edges.append(
                f"main.{table} SOURCE KEY(source_key) "
                f"REFERENCES {nodes}(node_key) "
                "DESTINATION KEY(target_key) "
                f"REFERENCES {nodes}(node_key) LABEL {label}"
            )
