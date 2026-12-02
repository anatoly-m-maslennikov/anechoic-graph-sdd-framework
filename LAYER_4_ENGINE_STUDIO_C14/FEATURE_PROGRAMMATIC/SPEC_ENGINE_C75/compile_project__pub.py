"""Compile a Project Structure snapshot and its startup Model modules."""

import argparse
from contextlib import redirect_stdout
from functools import partial
from io import StringIO
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    discover_native_project,
    resolve_native_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.sources__shared import (
    mark_startup_timing,
)
from .LAYER_1_SOURCE_ADAPTERS_C95._package__shared import SpecSnapshot
from .LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.\
    native._package__shared import load_native_model  # fmt: skip
from .LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.\
    manifest_compiler_CS1.manifest_compiler_CS1__shared \
    import write_model  # fmt: skip
from .LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.\
    manifest_compiler_CS1.ingestion._package__shared import (
        compile_ingested,
        compile_ingested_cli,
    )  # fmt: skip
from .LAYER_2_FORMAL_MODEL_C51.FEATURE_MODEL_VALIDATION.\
    FEATURE_MODEL_VALIDATION__shared \
    import open_admitted_model, open_serialized_model  # fmt: skip
from .LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__shared \
    import compile_structure  # fmt: skip
from .LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__rows \
    import (
        formal_structure_inputs,
        StructureAdmissionError,
        compile_structure_rows,
    )  # fmt: skip


def _project_root(root):
    if not isinstance(root, str):
        raise ValueError("Expected a Project root")
    root = Path(root)
    if not root.is_absolute() or root.resolve() != root:
        raise ValueError("Expected a canonical Project root")

    return root


def read_project_structure(root):
    root = _project_root(root)
    model = load_native_model()
    selected = discover_native_project(
        root, manifest_validator=lambda: model.validate_manifest
    )
    return {
        "structure": compile_structure(selected, model),
        "control_root": selected.control_root.as_posix(),
    }


def compile_static_structure(root):
    """Admit Static inputs against the selected Project's compiled Model."""
    root = _project_root(root)
    bootstrap = discover_native_project(
        root, manifest_validator=lambda: load_native_model().validate_manifest
    )
    with TemporaryDirectory(prefix="anechoic-static-model-") as stage:
        generation = Path(stage).resolve()
        fingerprint = write_model(generation, bootstrap.control_root)
        digest = sha256((generation / "model.json").read_bytes()).hexdigest()
        with open_admitted_model(generation, fingerprint, digest) as model:
            selection = _admit_selection(
                model,
                root,
                bootstrap.control_relative,
                bootstrap.manifest_sha256,
            )
            structure = compile_structure(selection, model)
    runtime = selection.parameters.get("runtime", {})
    config = runtime.get("iwe_console", runtime.get("workbench", {})).get(
        "import_graph", {}
    )
    if config is not False and not isinstance(config, dict):
        raise ValueError("import_graph must be a mapping or false")
    return {
        "structure": structure,
        "control_root": selection.control_root.as_posix(),
        "config": config or {},
    }


def compile_committed_catalog(
    args,
    spec_rows,
    manifest_path,
    *,
    accepted_model,
    model_inputs=None,
    alias_issues=(),
):
    """Build a catalog candidate from committed rows without a file scan."""
    snapshot = SpecSnapshot(spec_rows)
    if (
        not isinstance(manifest_path, str)
        or snapshot.lookup(manifest_path) is None
    ):
        raise ValueError("Missing Project Manifest in committed Spec snapshot")
    compile_snapshot = partial(
        _compile_snapshot, snapshot=snapshot, alias_issues=alias_issues
    )
    if model_inputs is None:
        with open_serialized_model(accepted_model) as model:
            structure = compile_snapshot(args, model, None, manifest_path)
        return {"model": accepted_model, "structure": structure}

    request = {
        **model_inputs,
        "accepted_model": accepted_model,
        "spec_rows": list(snapshot.rows),
        "manifest_path": manifest_path,
    }
    _assert_snapshot_sources(
        args.control_root, request["rows"], snapshot, manifest_path
    )
    outcome = compile_ingested(
        args, request, compile_structure, compile_snapshot=compile_snapshot
    )
    if "error" in outcome or outcome["model_diagnostics"]:
        raise ValueError(outcome.get("error") or outcome["model_diagnostics"])
    model = json.loads((args.generation / "model.json").read_bytes())
    return {"model": model, "structure": outcome["structure"]}


def _describe_committed(args, spec_rows, manifest_path, accepted_model, **_):
    from .LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.\
        manifest_compiler_CS1.manifest_compiler_CS1__shared import describe_committed_model  # fmt: skip

    snapshot = SpecSnapshot(spec_rows)
    model_inputs, payload = describe_committed_model(
        args.control_root, snapshot.rows
    )
    with open_serialized_model(accepted_model) as model:
        try:
            structure = formal_structure_inputs(
                args, model, snapshot.rows, manifest_path
            )
        except ValueError, StructureAdmissionError:
            structure = None
    return {
        "inputs": [["model_build", "project", payload], *(structure or ())],
        "structure_examined": structure is not None,
        "model_inputs": model_inputs,
    }


def _parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_root", type=Path)
    parser.add_argument("control_root")
    parser.add_argument("project_manifest_sha256")
    parser.add_argument("generation", type=Path)
    parser.add_argument("--build-model", action="store_true")
    parser.add_argument("--ingested-model", action="store_true")
    parser.add_argument("--committed-catalog", action="store_true")
    parser.add_argument("--formal-inputs", action="store_true")
    parser.add_argument("--verify-lean", action="store_true")
    parser.add_argument("--attest-model", action="store_true")
    parser.add_argument("--model-descriptor-sha256")
    args = parser.parse_args()
    if args.formal_inputs and not args.committed_catalog:
        parser.error("--formal-inputs requires --committed-catalog")
    if args.verify_lean and not args.build_model:
        parser.error("--verify-lean requires --build-model")
    if args.committed_catalog and (
        args.build_model
        or args.ingested_model
        or args.verify_lean
        or args.attest_model
        or args.model_descriptor_sha256 is not None
    ):
        parser.error("--committed-catalog requires a separate input snapshot")
    if args.ingested_model and (
        args.build_model
        or args.verify_lean
        or args.model_descriptor_sha256 is not None
    ):
        parser.error(
            "--ingested-model cannot be combined with other Model options"
        )
    if (
        not args.build_model
        and not args.ingested_model
        and not args.committed_catalog
        and args.model_descriptor_sha256 is None
    ):
        parser.error(
            "Structure refresh requires the admitted Model descriptor hash"
        )
    return args


def _compile_ingested(args):
    raw = json.load(sys.stdin)
    if not isinstance(raw, dict):
        raise ValueError("Invalid ingested Model request")
    snapshot_id = raw.pop("snapshot_id", None)
    alias_issues = raw.pop("structure_alias_issues", [])
    if not isinstance(alias_issues, list) or any(
        not isinstance(issue, dict)
        or set(issue) != {"relative_path", "template"}
        or any(
            not isinstance(value, str) or not value for value in issue.values()
        )
        for issue in alias_issues
    ):
        raise ValueError("Invalid Structure alias evidence")
    if raw.get("spec_rows") is None:
        if snapshot_id is not None or alias_issues:
            raise ValueError("Spec snapshot identity requires rows")
        sys.stdin = StringIO(json.dumps(raw))
        return compile_ingested_cli(args, compile_structure)
    if not isinstance(snapshot_id, str) or not snapshot_id.strip():
        raise ValueError("Missing Spec snapshot identity")
    snapshot = SpecSnapshot(raw["spec_rows"])
    _assert_snapshot_sources(
        args.control_root, raw["rows"], snapshot, snapshot_id
    )
    sys.stdin = StringIO(json.dumps(raw))
    output = StringIO()

    compile_snapshot = partial(
        _compile_snapshot, snapshot=snapshot, alias_issues=alias_issues
    )
    with redirect_stdout(output):
        compile_ingested_cli(
            args, compile_structure, compile_snapshot=compile_snapshot
        )
    result = json.loads(output.getvalue())
    result["snapshot_id"] = snapshot_id
    print(json.dumps(result, separators=(",", ":"), sort_keys=True))


def _compile_snapshot(
    args, model, _rows, manifest_path, *, snapshot, alias_issues
):
    return compile_structure_rows(
        args.project_root,
        args.control_root,
        args.project_manifest_sha256,
        model,
        snapshot.rows,
        manifest_path=manifest_path,
        alias_issues=alias_issues,
    )


def _assert_snapshot_sources(control_root, model_rows, snapshot, snapshot_id):
    for model_row in model_rows:
        path = str(Path(control_root) / model_row["source_path"])
        row = snapshot.lookup(path)
        if row is None or any(
            model_row[key] != row[key]
            for key in ("exact_ref", "metadata", "body")
        ):
            raise ValueError(
                "Model source does not match Spec snapshot " + snapshot_id
            )


def _compile_committed_cli(args):
    request = json.load(sys.stdin)
    if not isinstance(request, dict) or set(request) != {
        "basis",
        "spec_rows",
        "manifest_path",
        "accepted_model",
        "model_inputs",
        "alias_issues",
    }:
        raise ValueError("Invalid committed compiler request")
    basis = request.pop("basis")
    if (
        not isinstance(basis, list)
        or len(basis) != 2
        or any(not isinstance(part, str) or not part for part in basis)
    ):
        raise ValueError("Committed compiler needs a Project input basis")
    operation = (
        _describe_committed
        if args.formal_inputs
        else compile_committed_catalog
    )
    result = operation(args, **request)
    print(
        json.dumps(
            {"basis": basis, **result}, separators=(",", ":"), sort_keys=True
        )
    )


def main() -> None:
    args = _parse_args()
    if args.committed_catalog:
        return _compile_committed_cli(args)
    if args.ingested_model:
        _compile_ingested(args)
        return
    if args.build_model:
        bootstrap = resolve_native_project(
            args.project_root,
            args.control_root,
            validate_manifest=load_native_model().validate_manifest,
        )
        if bootstrap.manifest_sha256 != args.project_manifest_sha256:
            raise ValueError(
                "Project Manifest changed. Restart to apply its settings."
            )
        if args.verify_lean:
            write_model(
                args.generation, bootstrap.control_root, verify_lean=True
            )
        else:
            write_model(args.generation, bootstrap.control_root)
    _compile(args)


def _compile(args):
    descriptor = (args.generation / "model.json").read_bytes()
    digest = sha256(descriptor).hexdigest()
    if (
        args.model_descriptor_sha256 is not None
        and digest != args.model_descriptor_sha256
    ):
        raise ValueError("model descriptor hash mismatch")
    fingerprint = json.loads(descriptor)["model_sha256"]
    with open_admitted_model(args.generation, fingerprint, digest) as model:
        selection = _admit_selection(
            model,
            args.project_root,
            args.control_root,
            args.project_manifest_sha256,
        )
        snapshot = compile_structure(selection, model)
        mark_startup_timing("structure_ready", mode="built")
        if args.build_model:
            digest = _attest_generation(args, descriptor, model)
        mark_startup_timing(
            "model_ready", mode="built" if args.build_model else "reused"
        )
    if args.attest_model:
        snapshot = {"structure": snapshot, "model_descriptor_sha256": digest}
    print(json.dumps(snapshot, separators=(",", ":"), sort_keys=True))


def _admit_selection(model, root, control, manifest_sha256):
    selection = resolve_native_project(
        root,
        control,
        validate_manifest=model.validate_manifest,
        require_atom_state=model.requires_atom_state,
        require_atom_header=model.requires_atom_header,
        require_manifest_summary=model.declares_summary("Project Manifest"),
    )
    if selection.manifest_sha256 != manifest_sha256:
        raise ValueError(
            "Project Manifest changed. Restart to apply its settings."
        )
    return selection


def _attest_generation(args, descriptor, model):
    data = json.loads(descriptor)
    data["ticket_labels"] = model.ticket_labels
    data["module_sources"] = {
        name: (args.generation / "anechoic_runtime_model" / name).read_text(
            encoding="utf-8"
        )
        for name in data["modules"]
    }
    if any(
        sha256(source.encode("utf-8")).hexdigest() != data["modules"][name]
        for name, source in data["module_sources"].items()
    ):
        raise ValueError("Model modules changed during serialization")
    descriptor = json.dumps(data, sort_keys=True).encode("utf-8")
    (args.generation / "model.json").write_bytes(descriptor)
    return sha256(descriptor).hexdigest()


if __name__ == "__main__":
    try:
        main()
    except StructureAdmissionError as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1) from error
