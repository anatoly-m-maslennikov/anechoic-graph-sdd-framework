"""Publish a native capture through the existing Workbench DuckDB store."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Set
from functools import partial
from hashlib import sha256
from pathlib import PurePosixPath

from .component_projection import _write_components
from .content_schema import ContentRule, DeclarationSource, _schema_from_rules
from .graph_store import GraphState, register_graph
from .index_delta import MaterializationDelta
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import NativeCapture  # fmt: skip
from .native_relation_projection import _authored_edges as _authored_edges
from .native_relation_projection import _projected_rows, _relation_bindings
from .native_projection_rows import (
    _changed_native_rows,
    _components_changed,
    _native_rows,
)
from .query_store import QueryStore


def project_native(
    store: QueryStore,
    capture: NativeCapture,
    *,
    relation_types: Set[str],
    inverses: Mapping[str, str],
    component_ids: Iterable[str] = (),
    selection=None,
    use_retained: bool = False,
    before_commit: Callable[[GraphState], None] | None = None,
) -> None:
    """Replace the disposable projection. Relation declarations must be caller-validated."""
    if capture.errors or not capture.atoms:
        raise ValueError(
            "Cannot project a native capture with invalid carriers"
        )
    inverse = _relation_bindings(relation_types, inverses)
    rows = _native_rows(capture, relation_types, inverse, _projected_rows)
    content_schema = _native_content_schema()
    component_refs = [("Component", cid) for cid in sorted(set(component_ids))]
    rows[0]["_graph_references"] = component_refs
    with store._lock:
        connection = store._connection
        frontier = _native_frontier(
            store, rows, relation_types, inverses, component_refs
        )
        retained = _retained_frontier(connection, frontier, use_retained)

        def finish(graph: GraphState) -> None:
            _finish_native(store, graph, retained, rows, selection, frontier)
            if before_commit is not None:
                before_commit(graph)

        store.replace(
            rows,
            [],
            relation_types=set(relation_types),
            content_schema=content_schema,
            reuse=retained,
            before_commit=finish,
        )


def _native_frontier(store, rows, relation_types, inverses, component_refs):
    return sha256(
        repr(
            (
                11,
                store._schema_mode,
                sorted(relation_types),
                sorted(inverses.items()),
                component_refs,
                sorted(
                    (row["source_path"], row["_source_sha256"]) for row in rows
                ),
            )
        ).encode()
    ).hexdigest()


def _native_content_schema():
    return _schema_from_rules(
        [
            ContentRule(
                ("summary",),
                None,
                None,
                True,
                DeclarationSource(None, None, None),
            ),
        ]
    )


def project_native_delta(
    store: QueryStore,
    capture: NativeCapture,
    *,
    paths: set[PurePosixPath],
    relation_types: Set[str],
    inverses: Mapping[str, str],
    component_ids: Iterable[str] | None = None,
    selection=None,
    before_commit: Callable[[GraphState], None] | None = None,
) -> bool:
    """Publish touched owners together, or request a full projection for a layout change."""
    if capture.errors or not capture.atoms:
        raise ValueError(
            "Cannot project a native capture with invalid carriers"
        )
    touched, rows = _changed_native_rows(
        capture, paths, relation_types, inverses, _projected_rows
    )
    with store._lock:
        previous = store._projection
        if previous is None or set(previous.graph.edges) != set(
            relation_types
        ):
            return False
        prepared = _prepare_delta(previous, rows, touched, component_ids)
        if prepared is None:
            return False
        old_changed, new_changed, component_refs = prepared
        _apply_delta(
            store,
            capture,
            rows,
            touched,
            old_changed,
            new_changed,
            relation_types,
            inverses,
            component_refs,
            selection,
            before_commit,
        )
        return not store.schema_changed


def _apply_native_tables(
    connection, old, new, rows, components_changed, frontier, selection
):
    for row in old.values():
        connection.execute(
            "DELETE FROM internal.native_exact_refs WHERE reference = ?",
            [row["ref"]],
        )
    if new:
        connection.executemany(
            "INSERT INTO internal.native_exact_refs VALUES (?, ?)",
            [(row["ref"], row["_exact_ref"]) for row in new.values()],
        )
    if components_changed:
        _write_components(connection, rows, selection)
    connection.execute("DELETE FROM internal.native_frontier")
    connection.execute(
        "INSERT INTO internal.native_frontier VALUES (?)", [frontier]
    )


def _write_references(connection, rows) -> None:
    connection.execute(
        """CREATE TABLE internal.native_exact_refs AS
                SELECT unnest(?::VARCHAR[]) AS reference, unnest(?::VARCHAR[]) AS exact_ref""",
        [[row["ref"] for row in rows], [row["_exact_ref"] for row in rows]],
    )
    connection.execute("""CREATE OR REPLACE VIEW main.native_references AS
                SELECT relative_path, filename, status_group, reference,
                       CASE WHEN status_group = 'Current' THEN reference END AS stable_ref,
                       exact_ref
                FROM main.atoms JOIN internal.native_exact_refs USING (reference)""")


def _finish_native(store, graph, retained, rows, selection, frontier):
    connection = store._connection
    if retained:
        store.mark_graph_registration_changed()
        connection.execute("DROP PROPERTY GRAPH IF EXISTS anechoic")
        register_graph(connection, graph)
    else:
        _write_references(connection, rows)
        connection.execute(
            "DROP TABLE IF EXISTS main.native_legacy_references"
        )
        connection.execute("DROP TABLE IF EXISTS main.native_migration_paths")
        _write_components(connection, rows, selection)
        connection.execute(
            "CREATE TABLE internal.native_frontier(frontier VARCHAR NOT NULL)"
        )
        connection.execute(
            "INSERT INTO internal.native_frontier VALUES (?)",
            [frontier],
        )


def _delta_component_refs(old, new_changed, touched, component_ids):
    anchor = next(row for row in old.values() if "_graph_references" in row)
    component_refs = anchor["_graph_references"]
    anchor_path = anchor["source_path"]
    if anchor_path in touched:
        owner = new_changed.get(anchor_path) or next(
            (
                row
                for row in new_changed.values()
                if row["ref"] == anchor["ref"]
            ),
            None,
        )
        if owner is None:
            return None
        owner["_graph_references"] = component_refs
    if component_ids is not None and component_refs != [
        ("Component", cid) for cid in sorted(set(component_ids))
    ]:
        return None
    return component_refs


def _retained_frontier(connection, frontier, use_retained):
    return (
        use_retained
        and connection.execute(
            "SELECT 1 FROM information_schema.tables "
            "WHERE table_catalog = current_database() AND table_schema = "
            "'internal' AND table_name = 'native_frontier'"
        ).fetchone()
        is not None
        and connection.execute(
            "SELECT frontier FROM internal.native_frontier"
        ).fetchall()
        == [(frontier,)]
    )


def _source_changed(old_changed, new_changed, touched):
    return any(
        old_changed.get(path, {}).get("_source_sha256")
        != new_changed.get(path, {}).get("_source_sha256")
        or old_changed.get(path, {}).get("relation_edges_json")
        != new_changed.get(path, {}).get("relation_edges_json")
        for path in touched
    )


def _finish_delta(
    connection,
    old,
    new,
    rows,
    changed,
    frontier,
    selection,
    source_changed,
    before_commit,
    graph,
):
    _apply_native_tables(
        connection, old, new, rows, changed, frontier, selection
    )
    if source_changed and before_commit is not None:
        before_commit(graph)


def _apply_delta(
    store,
    capture,
    rows,
    touched,
    old_changed,
    new_changed,
    relation_types,
    inverses,
    component_refs,
    selection,
    before_commit,
):
    source_changed = _source_changed(old_changed, new_changed, touched)

    components_changed = _components_changed(old_changed, new_changed)
    connection = store._connection
    frontier = _native_frontier(
        store, capture.atoms, relation_types, inverses, component_refs
    )

    finish = partial(
        _finish_delta,
        connection,
        old_changed,
        new_changed,
        capture.atoms,
        components_changed,
        frontier,
        selection,
        source_changed,
        before_commit,
    )

    store.apply(
        rows,
        [],
        relation_types=set(relation_types),
        content_schema=_native_content_schema(),
        delta=MaterializationDelta(old_changed, new_changed, {}, {}),
        before_commit=finish,
    )


def _prepare_delta(previous, rows, touched, component_ids):
    old = {row["source_path"]: row for row in previous.atom_sources.values()}
    new_changed = {row["source_path"]: row for row in rows}
    component_refs = _delta_component_refs(
        old, new_changed, touched, component_ids
    )
    if component_refs is None:
        return None
    old_changed = {path: row for path, row in old.items() if path in touched}
    return old_changed, new_changed, component_refs
