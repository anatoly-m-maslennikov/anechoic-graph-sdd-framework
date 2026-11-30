"""Prepare and publish the native Realization Graph."""

from pathlib import Path, PurePosixPath

from FEATURE_PROGRAMMATIC.realization_sources__shared import (
    SOURCE_RECORDS,
    excluded_source_path,
)

from ... import boundary_tables
from ...import_cache import read_import_sources, replace_import_sources
from ...import_tables import replace_imports
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.\
    import_graph__shared import (
        is_trace_path,
    )  # fmt: skip
from .spec_trace import replace_native_traces


REALIZATION_PROJECTION_MODULE = (
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
    "FEATURE_IMPORT_GRAPH_C61.stg_projection__pub"
)


def exclude_directory(relative: str, control_relative: Path) -> bool:
    return not PurePosixPath(relative).is_relative_to(
        control_relative
    ) and excluded_source_path(relative, directory=True)


def test_asset_change(root: Path, relative: str) -> bool:
    parts = (root.name, *PurePosixPath(relative).parts)
    return any(
        test == parent + "__tests" and child == "assets"
        for parent, test, child in zip(
            parts, parts[1:], parts[2:], strict=False
        )
    )


def _measurements_changed(root, changes):
    return any(
        is_trace_path(path) or test_asset_change(root, path)
        for change in changes
        for key in ("old_path", "new_path")
        if (path := change.get(key)) is not None
    )


def prepare(
    store,
    client,
    selection,
    options,
    *,
    changes=None,
    force_parse=False,
    structure_changed=False,
):
    rebuild = structure_changed or bool(
        changes and _measurements_changed(selection.root, changes)
    )
    if (
        changes is not None
        and not rebuild
        and all(
            excluded_source_path(path)
            for change in changes
            for key in ("old_path", "new_path")
            if (path := change.get(key)) is not None
        )
    ):
        return None
    with store._lock:
        previous = read_import_sources(store._connection)
    snapshot = selection.structure_snapshot
    response = client.request(
        {
            "control_root": str(selection.control_root),
            "structure_snapshot": str(snapshot) if snapshot else None,
            "options": options,
            "previous": SOURCE_RECORDS.dump_python(previous, mode="json"),
            "changes": changes,
            "force_parse": force_parse,
            "rebuild": rebuild,
        }
    )
    if "error" in response:
        raise RuntimeError(response["error"])
    result = response["result"]
    if result is None:
        return None
    removed = set(result["removed"])
    sources = {
        path: source
        for path, source in previous.items()
        if path not in removed
    }
    sources.update(
        SOURCE_RECORDS.validate_python(result["changed"], strict=False)
    )
    return (
        previous,
        sources,
        result["facts"],
        result["trace"],
        result["boundaries"],
    )


def publish(store, graph, prepared) -> dict[str, str]:
    connection = store._connection
    previous, sources, facts, (traces, binding_states), boundaries = prepared
    nodes, occurrences, edges, tests, test_keys = facts
    replace_import_sources(connection, sources, previous)
    replace_imports(
        connection,
        graph,
        nodes,
        occurrences,
        edges,
        tests,
        sources=sources,
        test_keys=set(test_keys),
        mark_graph_changed=store.mark_graph_registration_changed,
    )
    replace_native_traces(connection, traces)
    boundary_tables.replace_boundaries(connection, boundaries)
    return binding_states
