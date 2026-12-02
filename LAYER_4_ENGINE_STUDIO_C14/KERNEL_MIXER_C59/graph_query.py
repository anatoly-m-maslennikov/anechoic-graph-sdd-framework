"""Read outgoing graph relations."""

from collections import defaultdict
from typing import Any


def read_relations(
    connection: Any, has_edges: bool, quote_identifier
) -> dict[tuple[str, str], dict[str, list[dict[str, object]]]]:
    """Read outgoing facts from the native graph."""
    if not has_edges:
        return {}
    descriptions = connection.execute(
        "SELECT label FROM describe_property_graph('anechoic') "
        "WHERE NOT is_vertex_table AND schema = 'internal' ORDER BY label"
    ).fetchall()
    outgoing: dict[tuple[str, str], dict[str, list[dict[str, object]]]] = (
        defaultdict(dict)
    )
    for (relation_type,) in descriptions:
        rows = connection.execute(
            "FROM GRAPH_TABLE (anechoic "
            f"MATCH "
            f"(source:Reference)-[edge:{quote_identifier(relation_type)}]"
            "->(target:Reference) "
            "COLUMNS (source.kind AS source_kind, source.ref AS source_ref, "
            "target.kind AS target_kind, target.ref AS target_ref, "
            "edge.derived AS derived)) "
            "ORDER BY source_kind, source_ref, target_kind, target_ref, "
            "derived"
        ).fetchall()
        for source_kind, source_ref, target_kind, target_ref, derived in rows:
            outgoing[(source_kind, source_ref)].setdefault(
                relation_type, []
            ).append(
                {
                    "kind": target_kind,
                    "reference": target_ref,
                    "derived": derived,
                }
            )
    return {source: dict(relations) for source, relations in outgoing.items()}
