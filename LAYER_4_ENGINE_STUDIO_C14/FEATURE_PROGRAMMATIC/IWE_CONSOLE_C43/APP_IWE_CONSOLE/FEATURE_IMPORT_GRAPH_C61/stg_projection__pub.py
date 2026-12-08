"""Prepare the Studio Realization snapshot for publication by the Kernel."""

import json
from hashlib import sha256
import sys
from pathlib import Path, PurePosixPath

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
from .python_module_bindings import python_module_bindings, python_unit_sites
from .stg_measurements import measure_realization
from .storage_imports import StorageImportOwners
from .trace_bindings import native_trace_snapshot


class CaptureFailure(ValueError):
    def __init__(self, error, capture):
        super().__init__(str(error))
        self.capture = capture


def _prepare(root, request):
    evidence = {
        "mode": "addressed" if request.get("changes") is not None else "full",
        "coverage": {"complete": [], "incomplete": []},
        "actions": {"replaced": [], "reused": [], "removed": []},
        "failures": [],
        "hashes": {},
    }
    try:
        return _prepare_capture(root, request, evidence)
    except (OSError, RuntimeError, ValueError, TypeError, KeyError) as error:
        if not evidence["failures"]:
            evidence["failures"].append(
                {
                    "path": ".",
                    "stage": "validation",
                    "code": "capture_failed",
                    "diagnostic": str(error),
                }
            )
        evidence["coverage"]["incomplete"].extend(
            evidence["coverage"]["complete"]
        )
        evidence["coverage"]["complete"] = []
        if not evidence["coverage"]["incomplete"]:
            evidence["coverage"]["incomplete"] = ["."]
        evidence["actions"]["removed"] = []
        evidence.pop("hashes", None)
        evidence["sources"] = {}
        evidence["hashes_complete"] = False
        raise CaptureFailure(error, evidence) from error


def _prepare_capture(root, request, evidence):
    previous = SOURCE_RECORDS.validate_python(
        request["previous"], strict=False
    )
    changes = request["changes"]
    if (
        changes is not None
        and not request["rebuild"]
        and not any(
            source.status == "read_error" for source in previous.values()
        )
        and not relevant_change(root, changes, previous)
    ):
        if not request.get("include_capture"):
            return None
        evidence["mode"] = "noop"
        evidence.pop("hashes")
        evidence["sources"] = {}
        evidence["hashes_complete"] = True
        return {"capture": evidence}
    roots, include, images = request["options"]
    witnesses = {}
    sources = capture(
        root,
        None if request["force_parse"] else previous,
        tuple(include),
        changes=changes,
        witnesses=witnesses,
        evidence=evidence,
    )
    control = Path(request["control_root"])
    snapshot_path = request["structure_snapshot"]
    snapshot, components = None, {".": "C00"}
    if snapshot_path is not None:
        snapshot_file = Path(snapshot_path)
        witnesses[snapshot_file] = _stat_signature(snapshot_file)
        if request.get("defer_analysis"):
            evidence["structure_sha256"] = sha256(
                snapshot_file.read_bytes()
            ).hexdigest()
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
        defer_state=request.get("defer_analysis", False),
    )
    bindings = {}
    trace = native_trace_snapshot(
        root,
        nodes,
        failures=evidence["failures"],
        witnesses=witnesses,
        bindings=bindings,
    )
    evidence["bindings"] = bindings
    for failure in evidence["failures"]:
        if failure["stage"] == "read":
            evidence["coverage"]["incomplete"].append(failure["path"])
    evidence["coverage"]["incomplete"] = sorted(
        set(evidence["coverage"]["incomplete"])
    )
    sizes = (
        _measurement_rows(root, control, snapshot, sources, nodes, tests)
        if request.get("include_measurements")
        else None
    )
    for relative, source in sources.items():
        witnesses.setdefault(root / relative, source.signature)
    drifted = next(
        (
            path
            for path, version in witnesses.items()
            if _stat_signature(path) != version
        ),
        None,
    )
    if drifted is not None:
        try:
            relative = drifted.relative_to(root).as_posix()
        except ValueError:
            relative = "."
        evidence["failures"].append(
            {
                "path": relative,
                "stage": "validation",
                "code": "input_drift",
                "diagnostic": "Realization Graph inputs changed during preparation",
            }
        )
        raise ValueError("Realization Graph inputs changed during preparation")
    changed = {
        path: source
        for path, source in sources.items()
        if previous.get(path) != source
    }
    evidence["actions"]["removed"] = sorted(previous.keys() - sources.keys())
    serialized = SOURCE_RECORDS.dump_python(sources, mode="json")
    hashes = evidence.pop("hashes")
    _reuse_hashes(request, evidence, sources, hashes)
    evidence["sources"] = {
        path: {"source": record, "sha256": hashes.get(path)}
        for path, record in serialized.items()
    }
    evidence["hashes_complete"] = all(
        row["sha256"] is not None for row in evidence["sources"].values()
    )
    return (
        {
            "capture": evidence,
            "changed": SOURCE_RECORDS.dump_python(changed, mode="json"),
            "removed": sorted(previous.keys() - sources.keys()),
            "facts": (nodes, occurrences, edges, tests, sorted(test_keys)),
            "boundaries": (
                declarations,
                access,
                None if request.get("defer_analysis") else state,
            ),
            "call_sites": call_sites,
            "trace": trace,
        }
        | ({"measurements": sizes} if sizes is not None else {})
        | ({"analysis_state": state} if request.get("defer_analysis") else {})
    )


def _reuse_hashes(request, evidence, sources, hashes):
    previous_hashes = request.get("previous_hashes", {})
    for path in evidence["actions"]["reused"]:
        item = previous_hashes.get(path, {})
        digest = item.get("sha256")
        if (
            item.get("signature") == sources[path].signature
            and isinstance(digest, str)
            and len(digest) == 64
            and all(char in "0123456789abcdef" for char in digest)
        ):
            hashes.setdefault(path, digest)


def _measurement_rows(root, control, snapshot, sources, nodes, tests):
    if snapshot is not None:
        try:
            return measure_realization(
                root, control, snapshot, set(sources), nodes, tests
            )
        except (OSError, RuntimeError, ValueError) as error:
            print(f"Component metrics unavailable: {error}", file=sys.stderr)
    return {}


def _trace_capture(root, nodes):
    failures, bindings, witnesses = [], {}, {}
    trace = native_trace_snapshot(
        root,
        nodes,
        failures=failures,
        witnesses=witnesses,
        bindings=bindings,
    )
    if any(
        _stat_signature(path) != before for path, before in witnesses.items()
    ):
        raise ValueError("Realization trace inputs changed during preparation")
    return {
        "trace": trace,
        "bindings": bindings,
        "failures": failures,
        "examined": [path.relative_to(root).as_posix() for path in witnesses],
    }


def _dispatch(root, request):
    operation = request["operation"]
    if operation == "python_module_bindings":
        return python_module_bindings(root, request["paths"])
    if operation == "python_unit_sites":
        return python_unit_sites(root, request["paths"])
    if operation == "prepare":
        return _prepare(root, request)
    if operation == "traces":
        nodes = request["nodes"]
        if not request.get("include_capture"):
            return native_trace_snapshot(root, nodes)
        return _trace_capture(root, nodes)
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
        except CaptureFailure as error:
            response = {"error": str(error), "capture": error.capture}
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
