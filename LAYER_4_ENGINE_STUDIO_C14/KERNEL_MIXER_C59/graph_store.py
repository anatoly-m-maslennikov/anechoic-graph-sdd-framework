"""Trusted DuckPGQ mappings for the public row projection."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
import hashlib
from typing import Any

from .graph_query import read_relations
from .graph_facts import _updated_edges
from .graph_facts import (
    GraphState as GraphState,
    Edge as Edge,
    Reference as Reference,
    _EDGE_KEYS as _EDGE_KEYS,
    edge_records as edge_records,
    _adjust_counts as _adjust_counts,
    _contribution_counts as _contribution_counts,
    quote_identifier as quote_identifier,
)
from .graph_import_projection import add_import_projection
from .index_delta import MaterializationDelta
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import canonical  # fmt: skip


def _hash(payload: Mapping[str, object]) -> str:
    return hashlib.sha256(canonical(payload).encode("utf-8")).hexdigest()


def graph_relations(connection: Any, *, has_edges: bool):
    """Read outgoing facts from the native graph."""
    return read_relations(connection, has_edges, quote_identifier)


def graph_state(
    atom_rows: Iterable[Mapping[str, object]],
    scope_rows: Iterable[Mapping[str, object]],
    relation_types: set[str] | None = None,
) -> GraphState:
    """Describe the graph facts without changing the database."""
    atoms, scopes = list(atom_rows), list(scope_rows)
    edges = edge_records([*atoms, *scopes])
    reference_counts, edge_counts = _contribution_counts(atoms, scopes, edges)

    by_type: dict[str, set[Edge]] = defaultdict(set)
    for edge in edge_counts:
        by_type[edge[4]].add(edge)
    if relation_types is not None:
        for relation_type in relation_types:
            by_type[relation_type]
    tables = {
        relation_type: quote_identifier(f"edge_{index}")
        for index, relation_type in enumerate(sorted(by_type), start=1)
    }
    return GraphState(
        frozenset(reference_counts),
        {name: frozenset(records) for name, records in by_type.items()},
        tables,
        dict(reference_counts),
        dict(edge_counts),
    )


def build_graph(
    connection: Any,
    atom_rows: Iterable[Mapping[str, object]],
    scope_rows: Iterable[Mapping[str, object]],
    relation_types: set[str] | None = None,
) -> GraphState:
    """Create the typed-reference graph over materialized rows."""
    state = graph_state(atom_rows, scope_rows, relation_types)
    connection.execute("CREATE SCHEMA internal")
    connection.execute(
        "CREATE TABLE internal.reference(kind VARCHAR, ref VARCHAR, hash "
        "VARCHAR NOT NULL, "
        "PRIMARY KEY(kind, ref))"
    )
    if state.references:
        connection.executemany(
            "INSERT INTO internal.reference VALUES (?, ?, ?)",
            [
                (kind, ref, _hash({"kind": kind, "ref": ref}))
                for kind, ref in sorted(state.references)
            ],
        )
    for relation_type, table in state.tables.items():
        connection.execute(
            f"CREATE TABLE internal.{table}(source_kind VARCHAR, source_ref "
            "VARCHAR, "
            "target_kind VARCHAR, target_ref VARCHAR, relation_type VARCHAR "
            "NOT NULL, "
            "derived BOOLEAN NOT NULL, hash VARCHAR NOT NULL)"
        )
        if state.edges[relation_type]:
            connection.executemany(
                f"INSERT INTO internal.{table} VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    (*edge, _hash(dict(zip(_EDGE_KEYS, edge, strict=False))))
                    for edge in state.edges[relation_type]
                ],
            )
    register_graph(connection, state)
    _create_relations_view(connection, state)
    return state


def _create_relations_view(connection, state):
    columns = ", ".join(_EDGE_KEYS)
    sources = [
        f"SELECT {columns} FROM internal.{table}"
        for table in state.tables.values()
    ]
    if not sources:
        sources = [
            "SELECT NULL::VARCHAR AS source_kind, NULL::VARCHAR AS "
            "source_ref, "
            "NULL::VARCHAR AS target_kind, NULL::VARCHAR AS target_ref, "
            "NULL::VARCHAR AS relation_type, NULL::BOOLEAN AS derived WHERE "
            "FALSE"
        ]
    connection.execute(
        "CREATE OR REPLACE VIEW main.relations AS "
        + " UNION ALL ".join(sources)
    )


def _check_native_imports(connection: Any, state: GraphState) -> None:
    if (
        any(
            records and name.casefold() == "imports"
            for name, records in state.edges.items()
        )
        and connection.execute(
            "SELECT 1 FROM information_schema.tables WHERE table_catalog = "
            "current_database() "
            "AND table_schema = 'main' AND table_name = 'import_nodes'"
        ).fetchone()
    ):
        raise ValueError(
            "Native IMPORTS relations conflict with realization Imports "
            "graph label"
        )


def register_graph(connection: Any, state: GraphState) -> None:
    """Register the current Atom graph and any published import projection."""
    _check_native_imports(connection, state)
    vertices = ["internal.reference LABEL Reference"]
    projected_edges: list[str] = []
    add_import_projection(connection, vertices, projected_edges)
    edges = [
        f"internal.{table} SOURCE KEY(source_kind, source_ref) "
        "REFERENCES internal.reference(kind, ref) "
        "DESTINATION KEY(target_kind, target_ref) REFERENCES "
        "internal.reference(kind, ref) "
        f"LABEL {quote_identifier(relation_type)}"
        for relation_type, table in state.tables.items()
        if not (projected_edges and relation_type.casefold() == "imports")
    ]
    edges.extend(projected_edges)
    sql = (
        "CREATE PROPERTY GRAPH anechoic VERTEX TABLES ("
        + ", ".join(vertices)
        + ")"
    )
    if edges:
        sql += " EDGE TABLES (" + ", ".join(edges) + ")"
    connection.execute(sql)


def update_graph(
    connection: Any,
    previous: GraphState,
    current: GraphState,
    atom_rows: Iterable[Mapping[str, object]],
    scope_rows: Iterable[Mapping[str, object]],
) -> GraphState:
    """Apply graph changes; a new relation layout needs a new declaration."""
    _check_native_imports(connection, current)
    if set(previous.edges) != set(current.edges):
        connection.execute("DROP PROPERTY GRAPH anechoic")
        connection.execute("DROP SCHEMA internal CASCADE")
        return build_graph(
            connection, atom_rows, scope_rows, set(current.edges)
        )
    _remove_edges(connection, previous, current)
    for kind, ref in previous.references - current.references:
        connection.execute(
            "DELETE FROM internal.reference WHERE kind = ? AND ref = ?",
            [kind, ref],
        )
    for kind, ref in current.references - previous.references:
        connection.execute(
            "INSERT INTO internal.reference VALUES (?, ?, ?)",
            [kind, ref, _hash({"kind": kind, "ref": ref})],
        )
    for relation_type, table in current.tables.items():
        added = current.edges[relation_type] - previous.edges[relation_type]
        if added:
            connection.executemany(
                f"INSERT INTO internal.{table} VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    (*edge, _hash(dict(zip(_EDGE_KEYS, edge, strict=False))))
                    for edge in added
                ],
            )
    return current


def _remove_edges(connection, previous, current):
    for relation_type, table in current.tables.items():
        removed = previous.edges[relation_type] - current.edges[relation_type]
        if removed:
            connection.executemany(
                f"DELETE FROM internal.{table} WHERE hash = ?",
                [
                    (_hash(dict(zip(_EDGE_KEYS, edge, strict=False))),)
                    for edge in removed
                ],
            )


def graph_delta_state(
    previous: GraphState,
    delta: MaterializationDelta,
    relation_types: set[str],
) -> tuple[GraphState, set[Reference], set[Reference], set[Edge], set[Edge]]:
    """Build the next graph state from owners in one delta."""
    if set(previous.edges) != relation_types:
        raise ValueError(
            "relation type layout changed; full graph rebuild is required"
        )
    old_edges, new_edges = _delta_edges(delta)
    old_references, old_edge_counts = _delta_counts(
        delta.old_atoms, delta.old_scopes, old_edges
    )
    new_references, new_edge_counts = _delta_counts(
        delta.new_atoms, delta.new_scopes, new_edges
    )
    reference_counts, removed_references, added_references = _adjust_counts(
        previous.reference_counts,
        old_references,
        new_references,
    )
    edge_counts, removed_edges, added_edges = _adjust_counts(
        previous.edge_counts,
        old_edge_counts,
        new_edge_counts,
    )
    edges = _updated_edges(previous, removed_edges, added_edges)
    candidate = GraphState(
        frozenset(reference_counts),
        edges,
        dict(previous.tables),
        reference_counts,
        edge_counts,
    )
    return (
        candidate,
        removed_references,
        added_references,
        removed_edges,
        added_edges,
    )


def _delta_edges(delta):
    old = edge_records([*delta.old_atoms.values(), *delta.old_scopes.values()])
    new = edge_records([*delta.new_atoms.values(), *delta.new_scopes.values()])
    return old, new


def _delta_counts(atoms, scopes, edges):
    return _contribution_counts(atoms.values(), scopes.values(), edges)


def apply_graph_delta(
    connection: Any,
    previous: GraphState,
    delta: MaterializationDelta,
    relation_types: set[str],
) -> tuple[GraphState, int]:
    """Apply a graph delta without scanning unchanged facts."""
    (
        candidate,
        removed_references,
        added_references,
        removed_edges,
        added_edges,
    ) = graph_delta_state(
        previous,
        delta,
        relation_types,
    )
    _check_native_imports(connection, candidate)
    for edge in removed_edges:
        table = candidate.tables[edge[4]]
        connection.execute(
            f"DELETE FROM internal.{table} WHERE hash = ?",
            [_hash(dict(zip(_EDGE_KEYS, edge, strict=False)))],
        )
    for kind, ref in removed_references:
        connection.execute(
            "DELETE FROM internal.reference WHERE kind = ? AND ref = ?",
            [kind, ref],
        )
    for kind, ref in added_references:
        connection.execute(
            "INSERT INTO internal.reference VALUES (?, ?, ?)",
            [kind, ref, _hash({"kind": kind, "ref": ref})],
        )
    for edge in added_edges:
        table = candidate.tables[edge[4]]
        connection.execute(
            f"INSERT INTO internal.{table} VALUES (?, ?, ?, ?, ?, ?, ?)",
            [*edge, _hash(dict(zip(_EDGE_KEYS, edge, strict=False)))],
        )
    return candidate, len(removed_references) + len(added_references) + len(
        removed_edges
    ) + len(added_edges)
