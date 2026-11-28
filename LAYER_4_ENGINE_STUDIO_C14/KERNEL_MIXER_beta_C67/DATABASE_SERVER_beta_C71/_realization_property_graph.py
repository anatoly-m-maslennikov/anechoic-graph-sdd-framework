"""Restore the Realization property graph."""


def _import_edges(reference):
    edges = [
        f"{table} SOURCE KEY(source_key) REFERENCES main.mrt_real_graph_import_nodes(node_key) "
        f"DESTINATION KEY(target_key) REFERENCES main.mrt_real_graph_import_nodes(node_key) LABEL {label}"
        for table, label in (
            ("main.mrt_real_graph_import_edges", "Imports"),
            ("realization_internal.int_package_tests", "TESTS"),
            ("realization_internal.int_package_tested_by", "IS_TESTED_BY"),
        )
    ]
    edges.extend(
        (
            "realization_internal.int_component_tests SOURCE KEY(source_key) REFERENCES main.mrt_real_graph_import_nodes(node_key) "
            f"DESTINATION KEY(target_kind, target_key) REFERENCES {reference}(kind, ref) LABEL TESTS_COMPONENT",
            "realization_internal.int_component_tested_by SOURCE KEY(source_kind, source_key) "
            f"REFERENCES {reference}(kind, ref) "
            "DESTINATION KEY(target_key) REFERENCES main.mrt_real_graph_import_nodes(node_key) LABEL COMPONENT_IS_TESTED_BY",
        )
    )
    return edges


def restore_property_graph(connection, has_table, native_edges, import_edges):
    """Reopen the graph catalog from the admitted tables."""
    connection.execute("DROP PROPERTY GRAPH IF EXISTS anechoic")
    imports = has_table(connection, "main", "mrt_real_graph_import_nodes")
    native = has_table(connection, "native_graph", "int_reference")
    if not imports and not native:
        return
    reference = (
        "native_graph.int_reference"
        if native
        else "realization_internal.int_component_reference"
    )
    vertices = [f"{reference} LABEL Reference"]
    edges = (
        native_edges(connection, reference, realization=imports)
        if native
        else []
    )
    if imports:
        vertices.append("main.mrt_real_graph_import_nodes LABEL ImportNode")
        edges.extend(import_edges(reference))
        if has_table(
            connection, "main", "mrt_real_graph_code_units"
        ) and has_table(connection, "main", "mrt_real_graph_code_unit_calls"):
            vertices.append("main.mrt_real_graph_code_units LABEL CodeUnit")
            edges.extend(
                (
                    "main.mrt_real_graph_code_units SOURCE KEY(module_key) REFERENCES main.mrt_real_graph_import_nodes(node_key) "
                    "DESTINATION KEY(node_key) REFERENCES main.mrt_real_graph_code_units(node_key) LABEL ModuleIncludes",
                    "main.mrt_real_graph_code_unit_calls SOURCE KEY(source_key) REFERENCES main.mrt_real_graph_code_units(node_key) "
                    "DESTINATION KEY(target_key) REFERENCES main.mrt_real_graph_code_units(node_key) LABEL Calls",
                )
            )
    sql = (
        "CREATE PROPERTY GRAPH anechoic VERTEX TABLES ("
        + ", ".join(vertices)
        + ")"
    )
    if edges:
        sql += " EDGE TABLES (" + ", ".join(edges) + ")"
    connection.execute(sql)
