"""Prepare and publish the native Realization Graph."""

import json
from pathlib import Path, PurePosixPath

from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    CALL_SITES,
    SOURCE_RECORDS,
    excluded_source_path,
    is_trace_path,
    request_realization,
)

from ... import boundary_tables
from ...import_cache import read_import_sources, replace_import_sources
from ...import_tables import replace_imports
from .spec_trace import replace_native_traces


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


def graph_command(
    selection,
    options,
    read_previous,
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
    snapshot = selection.structure_snapshot
    return {
        "operation": "prepare",
        "control_root": str(selection.control_root),
        "structure_snapshot": str(snapshot) if snapshot else None,
        "options": options,
        "previous": SOURCE_RECORDS.dump_python(read_previous(), mode="json"),
        "changes": changes,
        "force_parse": force_parse,
        "rebuild": rebuild,
        "include_measurements": True,
    }


def source_basis(store):
    with store._lock:
        return read_import_sources(store._connection)


def prepare(store, client, selection, options, **scope):
    previous = source_basis(store)
    command = graph_command(selection, options, lambda: previous, **scope)
    if command is None:
        return None
    operation = command.pop("operation")
    result = request_realization(client, operation, **command)
    return prepared_graph(previous, result)


def prepared_graph(previous, result):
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
    calls = result.get("call_sites")
    return (
        previous,
        sources,
        result["facts"],
        result["trace"],
        result["boundaries"],
        CALL_SITES.validate_python(calls) if calls is not None else None,
        result["measurements"],
    )


def receive_initial_graph(store, incoming, outgoing):
    with store._lock:
        previous = read_import_sources(store._connection)
    outgoing.write(SOURCE_RECORDS.dump_json(previous) + b"\n")
    outgoing.flush()
    reply = json.loads(incoming.readline())
    if "error" in reply:
        raise RuntimeError(reply["error"])
    if set(reply) != {"result"} or reply["result"] is None:
        raise ValueError("Initial Realization Graph is missing")
    return prepared_graph(previous, reply["result"])


def publish(store, graph, prepared):
    connection = store._connection
    previous, sources, facts, trace, boundaries, calls, measurements = prepared
    traces, binding_states = trace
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
    boundary_tables.replace_boundaries(
        connection, boundaries, call_sites=calls
    )
    return binding_states, measurements
