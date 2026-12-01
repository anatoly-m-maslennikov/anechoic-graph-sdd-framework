"""Prepare and publish the native Realization Graph."""

from pathlib import Path, PurePosixPath

from . import realization_staging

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
    read_hashes=None,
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
    previous = read_previous()
    hashes = {} if read_hashes is None else read_hashes()
    return {
        "operation": "prepare",
        "control_root": str(selection.control_root),
        "structure_snapshot": str(snapshot) if snapshot else None,
        "options": options,
        "previous": SOURCE_RECORDS.dump_python(previous, mode="json"),
        "changes": changes,
        "force_parse": force_parse
        or (
            changes is None
            and any(
                path not in hashes and row.status != "read_error"
                for path, row in previous.items()
            )
        ),
        "rebuild": rebuild,
        "include_measurements": True,
        "include_capture": True,
        "previous_hashes": hashes,
    }


def source_basis(store):
    with store._lock:
        staged = realization_staging.sources(store._connection)
        return (
            read_import_sources(store._connection)
            if staged is None
            else staged
        )


def hash_basis(store):
    with store._lock:
        return realization_staging.hashes(store._connection)


def prepare(store, client, selection, options, **scope):
    previous = source_basis(store)
    command = graph_command(
        selection,
        options,
        lambda: previous,
        lambda: hash_basis(store),
        **scope,
    )
    if command is None:
        return None
    operation = command.pop("operation")
    result = request_realization(client, operation, **command)
    return prepared_graph(previous, result)


def prepared_graph(previous, result, *, generation=None):
    if result is None:
        return None
    evidence = result.get("capture")
    if evidence is None:
        removed = set(result["removed"])
        sources = {
            path: source
            for path, source in previous.items()
            if path not in removed
        }
        sources.update(
            SOURCE_RECORDS.validate_python(result["changed"], strict=False)
        )
        digests = {}
    elif evidence["mode"] == "noop":
        return None
    else:
        sources, digests = realization_staging.unpack(previous, evidence)
    calls = result.get("call_sites")
    return (
        previous,
        sources,
        result["facts"],
        result["trace"],
        result["boundaries"],
        CALL_SITES.validate_python(calls) if calls is not None else None,
        result["measurements"],
        (generation, digests, evidence),
    )


def publish(store, graph, prepared, *, selection, model_pin):
    connection = store._connection
    (
        previous,
        sources,
        facts,
        trace,
        boundaries,
        calls,
        measurements,
        capture,
    ) = prepared
    generation, digests, evidence = capture
    if evidence is not None:
        context = _context(generation, selection, model_pin)
        realization_staging.publish(
            connection, context, sources, digests, evidence
        )
        if "bindings" in evidence:
            realization_staging.publish_bindings(
                connection, context, evidence["bindings"]
            )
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


def record_failure(connection, evidence):
    realization_staging.record_failure(connection, evidence)


def _context(generation, selection, model_pin):
    return (
        generation,
        selection.instance_id,
        selection.manifest_sha256,
        model_pin[1] if model_pin else None,
    )


def publish_trace_evidence(
    connection, result, selection, model_pin, generation=None
):
    realization_staging.publish_bindings(
        connection,
        _context(generation, selection, model_pin),
        result["bindings"],
        examined=result["examined"],
        failures=result["failures"],
    )
