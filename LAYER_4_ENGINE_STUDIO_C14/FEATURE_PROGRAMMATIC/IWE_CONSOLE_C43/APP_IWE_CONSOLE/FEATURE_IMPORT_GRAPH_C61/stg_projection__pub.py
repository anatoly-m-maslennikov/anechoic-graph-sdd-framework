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
from .SOURCE_CAPTURE.SOURCE_CAPTURE__shared import capture, relevant_change
from .stg_boundaries import prepare_boundaries
from .stg_lint import lint_realization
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
    sources = capture(
        root,
        None if request["force_parse"] else previous,
        tuple(include),
        changes=changes,
    )
    control = Path(request["control_root"])
    snapshot_path = request["structure_snapshot"]
    snapshot, components = None, {".": "C00"}
    if snapshot_path is not None:
        snapshot = read_structure(Path(snapshot_path))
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
    boundaries = prepare_boundaries(
        root, control, snapshot, sources, nodes, roots, components, images
    )
    changed = {
        path: source
        for path, source in sources.items()
        if previous.get(path) != source
    }
    return {
        "changed": SOURCE_RECORDS.dump_python(changed, mode="json"),
        "removed": sorted(previous.keys() - sources.keys()),
        "facts": (nodes, occurrences, edges, tests, sorted(test_keys)),
        "boundaries": boundaries,
        "trace": native_trace_snapshot(root, nodes),
    }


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
