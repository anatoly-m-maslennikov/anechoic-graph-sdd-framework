"""Run Studio Structure, Architecture and static import and call checks on a local Project snapshot."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from ARCHITECTURE_C215.formal_spec_engine__shared import compile_formal_specs
from ARCHITECTURE_C215.local_lean_compiler import LocalLeanCompiler
from IMPLEMENTATION_ANALYSIS_C216.local_conformance import check_spec_bind
from PROJECT_STRUCTURE_C214.structure_engine__shared import compile_structure


def _json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


def _pin(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def compile_local_canon(model_source, snapshot, compiler):
    model = json.loads(model_source)
    rows = snapshot["declarations"]
    project, components, endpoints, structure_warnings = compile_structure(
        model, rows
    )
    principals = {
        component_id: identity["name"]
        for component_id, identity in components.items()
    }
    if project is not None:
        principals[project["id"]] = project["name"]

    def check_endpoint(identity, contract, solution, **scope):
        checked = compiler.check_endpoint(
            identity, contract, solution, **scope
        )
        compiler.check_imports(identity["id"], snapshot["exports"], principals)
        return checked

    specs, spec_warnings = compile_formal_specs(
        model,
        project,
        components,
        endpoints,
        rows,
        check_endpoint,
        compiler.check_call,
    )
    structure = {
        "project": project,
        "components": components,
        "endpoints": endpoints,
    }
    return structure, specs, (structure_warnings, spec_warnings), principals


def verify_local(model_source, snapshot, root, compiler):
    required = snapshot.get("required_endpoints", None)
    if "required_endpoints" in snapshot and (
        not isinstance(required, list)
        or any(
            not isinstance(identifier, str) or not identifier
            for identifier in required
        )
    ):
        raise ValueError("required_endpoints must be a list of Endpoint IDs")
    structure, specs, warnings, principals = compile_local_canon(
        model_source, snapshot, compiler
    )
    realization = check_spec_bind(
        root,
        snapshot["component_folders"],
        structure["endpoints"],
        snapshot["bindings"],
        specs,
        snapshot["exports"],
        compiler,
        principals,
        required_endpoints=required,
    )
    return {
        "basis": {
            "model": _pin(model_source),
            "structure": _pin(_json(structure)),
            "architecture": _pin(_json(specs)),
            "snapshot": _pin(_json(snapshot)),
        },
        "structure": structure,
        "formal_specs": specs,
        "realization": realization,
        "implementation_behavior": {
            "status": "unverified",
            "reason": "Static import and call checks do not execute the bound code or compare its results and effects.",
        },
        "structure_warnings": warnings[0],
        "spec_warnings": warnings[1],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("source_root", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--lean", type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    policy = (
        repo
        / "_anechoic_anechoic/ENGINE_STUDIO_C200/_SPEC/FORMAL_LEAN/policy-library"
    )
    with TemporaryDirectory() as directory:
        compiler = LocalLeanCompiler(
            args.lean.resolve(), Path(directory) / "architecture", policy
        )
        evidence = verify_local(
            args.model.read_text(),
            json.loads(args.snapshot.read_text()),
            args.source_root,
            compiler,
        )
    with args.receipt.open("x") as report:
        report.write(json.dumps(evidence, indent=2) + "\n")
    verdicts = {
        finding["status"] for finding in evidence["realization"]["findings"]
    }
    if "violation" in verdicts:
        return 1
    return 2 if "unverified" in verdicts else 0


if __name__ == "__main__":
    raise SystemExit(main())
