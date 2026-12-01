"""Measure direct Component specifications and combine them with Realization measurements."""

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    structure.structure__shared import (
        realization_component_paths as _component_paths,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    request_realization,
    text_line_count,
)


def realization_component_paths(selection, snapshot, folders):
    return _component_paths(
        selection.root, selection.control_root, snapshot, folders
    )


def _spec_sizes(capture, prefix, totals):
    edges = {
        edge["source_ref"]: (edge["target_kind"], edge["target_ref"])
        for edge in capture.containment
    }
    for row in capture.atoms:
        if row["status_group"] != "Current" or not row["id"].startswith(
            prefix + "-S-"
        ):
            continue
        target = edges.get(row["ref"])
        seen = set()
        while target and target[0] == "Atom" and target[1] not in seen:
            seen.add(target[1])
            target = edges.get(target[1])
        if target and target[0] == "Component" and target[1] in totals:
            values = totals[target[1]]
            body = row["_content_bytes"]
            values[0] += row["_source_bytes"]
            values[1] += len(body)
            values[2] += text_line_count(body)


def refresh_spec_sizes(connection, capture, prefix):
    """Recount Spec sizes using the existing realization measurements."""
    totals = {}
    offsets = {"implementation": 3, "test_code": 5, "test_assets": 7}
    for component, denominator, size, lines in connection.execute("""
        SELECT component_id, denominator, round(realization_kb * 1000)::BIGINT, realization_lines
        FROM main.component_metrics WHERE denominator IN ('implementation', 'test_code', 'test_assets')
    """).fetchall():
        offset = offsets[denominator]
        totals.setdefault(component, [0] * 9)[offset : offset + 2] = [
            size,
            lines,
        ]
    _spec_sizes(capture, prefix, totals)
    return [(component, *sizes) for component, sizes in totals.items()]


def measure_components(
    selection, capture, source_paths, nodes, test_edges, *, client
):
    snapshot = selection.structure_snapshot
    if snapshot is None:
        return []
    measurement = request_realization(
        client,
        "measure",
        control_root=str(selection.control_root),
        structure_snapshot=str(snapshot),
        sources=source_paths,
        nodes=nodes,
        tests=test_edges,
    )
    return combine_component_sizes(
        capture, selection.project_prefix, measurement
    )


def combine_component_sizes(capture, prefix, measurement):
    totals = {
        component: [0, 0, 0, *values]
        for component, values in measurement.items()
    }
    _spec_sizes(capture, prefix, totals)
    return [(cid, *values) for cid, values in totals.items()]
