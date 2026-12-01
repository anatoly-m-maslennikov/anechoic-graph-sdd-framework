"""Prepare the Studio Realization snapshot for publication by the Kernel."""

import json
from pathlib import Path, PurePosixPath
import sys

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    structure.structure__shared import (
        parse_structure,
        read_structure,
        realization_component_paths,
    )  # fmt: skip
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    SOURCE_RECORDS,
)

from .RESOLUTION.RESOLUTION__shared import resolve_realization
from .SOURCE_CAPTURE.SOURCE_CAPTURE__shared import (
    _stat_signature,
    capture,
    relevant_change,
)
from .stg_boundaries import prepare_boundaries
from .stg_lint import lint_realization
from .storage_imports import StorageImportOwners
from .stg_measurements import measure_realization
from .trace_bindings import native_trace_snapshot


def _prepare(root, request):
    previous = SOURCE_RECORDS.validate_python(
        request["previous"], strict=False
    )
    changes = request["changes"]
    if (
        changes is not None
        and not request["rebuild"]
        and not relevant_change(root, changes, previous)
    ):
        return None
    roots, include, images = request["options"]
    witnesses = {}
    sources = capture(
        root,
        None if request["force_parse"] else previous,
        tuple(include),
        changes=changes,
        witnesses=witnesses,
    )
    control = Path(request["control_root"])
    snapshot_path = request["structure_snapshot"]
    snapshot, components = None, {".": "C00"}
    if snapshot_path is not None:
        snapshot_file = Path(snapshot_path)
        witnesses[snapshot_file] = _stat_signature(snapshot_file)
        snapshot = read_structure(snapshot_file)
        folders = {PurePosixPath(path).parent for path in sources}
        components = realization_component_paths(
            root, control, snapshot, folders
        )
    nodes, occurrences, edges, tests, test_keys = resolve_realization(
        root,
        sources,
        roots,
        components=components,
        python_image_imports=images,
    )
    declarations, access, state, call_sites = prepare_boundaries(
        root,
        control,
        snapshot,
        sources,
        nodes,
        roots,
        components,
        images,
        import_occurrences=occurrences,
    )
    trace = native_trace_snapshot(root, nodes)
    sizes = (
        _measurement_rows(root, control, snapshot, sources, nodes, tests)
        if request.get("include_measurements")
        else None
    )
    for relative, source in sources.items():
        witnesses.setdefault(root / relative, source.signature)
    if any(
        _stat_signature(path) != version for path, version in witnesses.items()
    ):
        raise ValueError("Realization Graph inputs changed during preparation")
    changed = {
        path: source
        for path, source in sources.items()
        if previous.get(path) != source
    }
    return {
        "changed": SOURCE_RECORDS.dump_python(changed, mode="json"),
        "removed": sorted(previous.keys() - sources.keys()),
        "facts": (nodes, occurrences, edges, tests, sorted(test_keys)),
        "boundaries": (declarations, access, state),
        "call_sites": call_sites,
        "trace": trace,
    } | ({"measurements": sizes} if sizes is not None else {})


def _measurement_rows(root, control, snapshot, sources, nodes, tests):
    if snapshot is not None:
        try:
            return measure_realization(
                root, control, snapshot, set(sources), nodes, tests
            )
        except (OSError, RuntimeError, ValueError) as error:
            print(f"Component metrics unavailable: {error}", file=sys.stderr)
    return {}


def _dispatch(root, request):
    operation = request["operation"]
    if operation == "prepare":
        return _prepare(root, request)
    if operation == "traces":
        return native_trace_snapshot(root, request["nodes"])
    if operation == "measure":
        return measure_realization(
            root,
            Path(request["control_root"]),
            read_structure(Path(request["structure_snapshot"])),
            set(request["sources"]),
            request["nodes"],
            request["tests"],
        )
    if operation == "lint":
        return lint_realization(
            root,
            Path(request["control_root"]),
            parse_structure(request["structure"].encode("utf-8")),
            request["config"],
            request["import_component"],
            request["check_state"],
            request["require_state"],
            check_calls=request.get("check_calls", False),
            storage_import_owners=(
                StorageImportOwners.model_validate(
                    request["storage_import_owners"]
                )
                if "storage_import_owners" in request
                else None
            ),
        )
    raise ValueError(f"Unknown Realization operation {operation!r}")


def main():
    root = Path(sys.argv[1]).resolve()
    for line in sys.stdin.buffer:
        try:
            result = _dispatch(root, json.loads(line))
            response = {"result": result}
        except (
            OSError,
            RuntimeError,
            ValueError,
            TypeError,
            KeyError,
        ) as error:
            response = {"error": str(error)}
        print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
