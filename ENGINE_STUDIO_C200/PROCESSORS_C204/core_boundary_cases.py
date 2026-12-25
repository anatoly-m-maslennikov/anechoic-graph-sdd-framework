"""Bounded, deterministic generated controls for C213→C214→C215→C216.

Usage: core_boundary_cases.py MODEL_JSON OUTPUT_JSON --lean LEAN
MODEL_JSON is the published Model export (not a verify_foundation receipt).
Findings about Python source are static evidence, never behavioral proof.
"""

import argparse
import hashlib
import json
from copy import deepcopy
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from ARCHITECTURE_C215.formal_spec_engine__shared import (
    RejectedSpec,
    compile_formal_specs,
)
from ARCHITECTURE_C215.local_lean_compiler import LocalLeanCompiler
from formal_spec_fixture import declare_endpoint
from IMPLEMENTATION_ANALYSIS_C216.local_conformance import check_spec_bind
from PROJECT_STRUCTURE_C214.structure_engine__shared import compile_structure
from source_binding_fixture import source_bindings
from verify_foundation import STUDIO_SPEC, identity
from verify_local import verify_local
from verify_local_checks import snapshot


def _warning(warnings, source):
    relevant = [
        item["diagnostic"] for item in warnings if item["source"] == source
    ]
    assert len(relevant) == 1, (source, warnings)
    return relevant[0]


def _check_structure_cases(model, project, component, endpoint, record):
    baseline = [project, component, endpoint]
    p, c, e, warnings = compile_structure(model, baseline)
    assert p and set(c) == {"C301"} and set(e) == {"EP11"} and not warnings

    for parent, order in product(
        ("C300", "C999"),
        ("unordered", "missing_flag", "ordered_without_number"),
    ):
        parameters = {
            "order": {"ordered": False}
            if order == "unordered"
            else ({} if order == "missing_flag" else {"ordered": True}),
            "execution": "In-Process",
        }
        altered = {
            **component,
            "identity": {
                **component["identity"],
                "parent": parent,
                "parameters": parameters,
            },
        }
        _, components, endpoints, warnings = compile_structure(
            model, [project, altered, endpoint]
        )
        valid = parent == "C300" and order == "unordered"
        diagnostic = None if valid else _warning(warnings, "component.md")
        record(
            "Model→Structure/component",
            f"parent={parent};order={order}",
            "admitted" if valid else "rejected",
            "admitted" if "C301" in components else "rejected",
            diagnostic,
            None
            if valid
            else (
                "Parent C999"
                if order == "unordered"
                else "Expected Order"
                if order == "missing_flag"
                else "Parameters violate"
            ),
            {
                "endpoints": sorted(endpoints),
                "model_template": "component_declaration",
            },
        )
        assert ("EP11" in endpoints) == valid

    for owner, required in product(("C301", "C999"), (False, True)):
        configured = deepcopy(project)
        configured["identity"]["parameters"] = {
            "require_endpoint_flow": required
        }
        altered = deepcopy(endpoint)
        altered["identity"]["owner"] = owner
        _, _, endpoints, warnings = compile_structure(
            model, [configured, component, altered]
        )
        valid = owner == "C301" and not required
        record(
            "Model→Structure/endpoint",
            f"owner={owner};flow_required={required}",
            "admitted" if valid else "rejected",
            "admitted" if "EP11" in endpoints else "rejected",
            None if valid else _warning(warnings, "endpoint.md"),
            None
            if valid
            else (
                "Unavailable Endpoint owner"
                if owner == "C999"
                else "Endpoint flow required"
            ),
            {"model_template": "declared_package"},
        )


def _check_formal_declarations(model, structure, rows, compiler, record):
    p, c, e = structure
    *ancestors, provider, consumer = rows
    for source, solution in product(
        ("matching", "misbound"), ("valid", "wrong_type")
    ):
        candidate = deepcopy(provider)
        if source == "misbound":
            candidate["identity"]["owner"] = "C302"
        if solution == "wrong_type":
            candidate["formal_solution"] = declare_endpoint(
                "serve", wrong_solution_type=True
            )["formal_solution"]
        selected, issues = compile_formal_specs(
            model,
            p,
            c,
            e,
            [*ancestors, candidate, consumer],
            compiler.check_endpoint,
            compiler.check_call,
        )
        diagnostics = {
            item["endpoint_id"]: item["diagnostic"] for item in issues
        }
        valid = source == "matching" and solution == "valid"
        expected = "admitted" if valid else "rejected"
        actual = (
            "admitted" if set(selected) == {"EP11", "EP12"} else "rejected"
        )
        assert (
            (set(selected) == set() and set(diagnostics) == {"EP11", "EP12"})
            if not valid
            else not issues
        ), (source, solution, selected, issues)
        record(
            "Structure→Formal Spec/declaration",
            f"source={source};solution={solution}",
            expected,
            actual,
            None if valid else diagnostics["EP11"],
            None
            if valid
            else (
                "does not match its published Endpoint"
                if source == "misbound"
                else "Solution has type Nat"
            ),
            {
                "admitted": sorted(selected),
                "dependent_diagnostic": diagnostics.get("EP12"),
            },
        )
        if not valid:
            assert "Unavailable Formal Spec" in diagnostics["EP12"]

    for source, definition in product(
        ("matching", "stale"), ("present", "missing")
    ):
        candidate = deepcopy(provider)
        if source == "stale":
            candidate["source"] = "other.md"
        if definition == "missing":
            del candidate["formal_solution"]
        selected, issues = compile_formal_specs(
            model,
            p,
            c,
            e,
            [*ancestors, candidate, consumer],
            compiler.check_endpoint,
            compiler.check_call,
        )
        diagnostics = {
            item["endpoint_id"]: item["diagnostic"] for item in issues
        }
        valid = source == "matching" and definition == "present"
        assert set(selected) == ({"EP11", "EP12"} if valid else set()), (
            source,
            definition,
            issues,
        )
        record(
            "Structure→Formal Spec/definition",
            f"source={source};definition={definition}",
            "admitted" if valid else "rejected",
            "admitted" if "EP11" in selected else "rejected",
            diagnostics.get("EP11"),
            None
            if valid
            else (
                "does not match its published Endpoint"
                if source == "stale"
                else "Expected a Formal Contract and Formal Solution"
            ),
            {"dependent_diagnostic": diagnostics.get("EP12")},
        )


def _check_formal_calls(model, structure, rows, compiler, record):
    p, c, e = structure
    *ancestors, provider, consumer = rows
    for request, caller in product(("Unit", "Nat"), ("Consumer", "Foreign")):
        changed_provider = {
            **provider,
            **declare_endpoint("serve", callers=[caller]),
        }
        changed_consumer = {
            **consumer,
            **declare_endpoint(
                "consume", ("C301", "serve"), call_request=request
            ),
        }
        selected, issues = compile_formal_specs(
            model,
            p,
            c,
            e,
            [*ancestors, changed_provider, changed_consumer],
            compiler.check_endpoint,
            compiler.check_call,
        )
        diagnostics = {
            item["endpoint_id"]: item["diagnostic"] for item in issues
        }
        valid = request == "Unit" and caller == "Consumer"
        assert set(selected) == ({"EP11", "EP12"} if valid else {"EP11"}), (
            request,
            caller,
            selected,
            issues,
        )
        record(
            "Structure→Formal Spec/call",
            f"request={request};caller={caller}",
            "admitted" if valid else "rejected",
            "admitted" if "EP12" in selected else "rejected",
            diagnostics.get("EP12"),
            None
            if valid
            else ("call.request" if request == "Nat" else "call_admitted"),
            {"provider_admitted": "EP11" in selected},
        )

    fixture = declare_endpoint("consume", ("C301", "serve"))
    base_solution = fixture["formal_solution"]
    for label, solution, diagnostic in (
        ("valid", base_solution, None),
        (
            "missing_reply",
            base_solution.replace(
                ".call (.respond .report observed) fun _ => .finish []",
                ".finish []",
            ),
            "unsolved goals",
        ),
        (
            "unexpected_effect",
            base_solution.replace(
                ".finish []", '.finish [.write_db "foreign"]'
            ),
            "unsolved goals",
        ),
    ):
        try:
            compiler.check_endpoint(
                e["EP12"], fixture["formal_contract"], solution
            )
        except RejectedSpec as issue:
            observed, message = "rejected", str(issue)
        else:
            observed, message = "admitted", None
        record(
            "Formal Spec/local-proof",
            label,
            "admitted" if label == "valid" else "rejected",
            observed,
            message,
            diagnostic,
        )


def _check_realization(model_text, root, compiler, record):
    source_root = root / "sources"
    source_root.mkdir()
    local = snapshot(source_root)
    verified = verify_local(model_text, local, source_root, compiler)
    assert set(verified["formal_specs"]) == {"EP11", "EP12", "EP13"}, verified[
        "spec_warnings"
    ]
    assert verified["implementation_behavior"]["status"] == "unverified"
    structure = verified["structure"]
    principals = {
        key: value["name"] for key, value in structure["components"].items()
    }
    principals[structure["project"]["id"]] = structure["project"]["name"]

    def binding_check(bindings, required):
        return check_spec_bind(
            source_root,
            local["component_folders"],
            structure["endpoints"],
            bindings,
            verified["formal_specs"],
            local["exports"],
            compiler,
            principals,
            required_endpoints=required,
        )

    selected_binding = next(
        row for row in local["bindings"] if row["endpoint_id"] == "EP11"
    )
    for pin, unit in product(("current", "stale"), ("serve", "absent")):
        changed = {
            **selected_binding,
            "sha256": selected_binding["sha256"]
            if pin == "current"
            else "0" * 64,
            "unit": unit,
        }
        result = binding_check([changed], ["EP11"])
        valid = pin == "current" and unit == "serve"
        relevant = [
            item
            for item in result["findings"]
            if item["endpoint_id"] == "EP11"
        ]
        record(
            "Formal Spec→Realization/binding",
            f"pin={pin};unit={unit}",
            "bound" if valid else "unverified",
            "bound" if "EP11" in result["bound_endpoints"] else "unverified",
            relevant[0]["reason"] if relevant else None,
            None
            if valid
            else "Source hash changed or Code Unit does not resolve uniquely",
            {"source_sha256": selected_binding["sha256"]},
        )
    wrong_owner = {**selected_binding, "endpoint_id": "EP12"}
    ownership = binding_check([wrong_owner], ["EP12"])
    reason = next(
        row["reason"]
        for row in ownership["findings"]
        if row["path"] == wrong_owner["path"]
    )
    record(
        "Formal Spec→Realization/ownership",
        "provider Code Unit bound as consumer Endpoint",
        "unverified",
        "bound" if "EP12" in ownership["bound_endpoints"] else "unverified",
        reason,
        "Component ownership cannot be bound",
    )

    for presence, scope in product(
        ("present", "missing"), ("published", "unknown")
    ):
        required = ["EP11" if scope == "published" else "EP99"]
        result = binding_check(
            [selected_binding] if presence == "present" else [], required
        )
        finding = next(
            (item for item in result["findings"] if item["kind"] == "binding"),
            None,
        )
        valid = presence == "present" and scope == "published"
        record(
            "Formal Spec→Realization/scope",
            f"binding={presence};scope={scope}",
            "bound" if valid else "unverified",
            "bound"
            if required[0] in result["bound_endpoints"]
            else "unverified",
            finding["reason"] if finding else None,
            None
            if valid
            else (
                "missing from the published Structure"
                if scope == "unknown"
                else "no source binding"
            ),
        )

    consumer_findings = [
        item
        for item in verified["realization"]["findings"]
        if item["endpoint_id"] == "EP12"
    ]
    observed = {(item["kind"], item["status"]) for item in consumer_findings}
    assert {
        ("import", "admitted"),
        ("import", "violation"),
        ("call", "admitted"),
        ("call", "violation"),
        ("call", "unverified"),
    } <= observed, consumer_findings
    record(
        "Formal Spec→Realization/sites",
        "checked imports and calls",
        "static-mixed",
        "static-mixed",
        evidence={"findings": consumer_findings, "behavioral_proof": False},
    )
    bindings = source_bindings()
    assert len(bindings) == 3 and all(
        row["evidence"] == "compiler Code Unit located" for row in bindings
    )
    return local, bindings, consumer_findings


def run(model_text, lean):
    try:
        model = json.loads(model_text)
    except (UnicodeError, json.JSONDecodeError) as error:
        raise ValueError("Invalid C213 Model JSON for core checks") from error
    templates = {row["id"]: row for row in model["templates"]}
    assert {
        "project_declaration",
        "component_declaration",
        "declared_package",
    } <= templates.keys()
    assert model.get("component_parameter_profiles"), (
        "Model must publish Component Parameters profiles"
    )
    cases = []
    uncovered = [
        "No execution of bound Python Code Units or comparison of runtime outputs/effects",
        "No exhaustive Model template/profile/property search; selected cartesian identity controls only",
        "No external database publication or cross-process persistence check",
        "No cross-language realization or dynamic Python target resolution proof",
    ]

    def record(
        boundary,
        label,
        expected,
        actual,
        diagnostic=None,
        expected_diagnostic=None,
        evidence=None,
    ):
        assert actual == expected, (
            boundary,
            label,
            expected,
            actual,
            diagnostic,
        )
        if expected_diagnostic is not None:
            assert (
                diagnostic is not None and expected_diagnostic in diagnostic
            ), (boundary, label, diagnostic)
        cases.append(
            {
                "boundary": boundary,
                "case": label,
                "expected": expected,
                "verdict": actual,
                "diagnostic": diagnostic,
                "evidence": evidence or {},
            }
        )

    project = identity(
        "project.md",
        "project_declaration",
        id="C300",
        name="Generated Project",
    )
    component = identity(
        "component.md",
        "component_declaration",
        id="C301",
        name="Provider",
        parent="C300",
    )
    endpoint = identity(
        "endpoint.md",
        "declared_package_manifest",
        id="EP11",
        name="serve",
        owner="C301",
    )
    _check_structure_cases(model, project, component, endpoint, record)

    with TemporaryDirectory(prefix="core-boundary-") as temp:
        root = Path(temp)
        compiler = LocalLeanCompiler(
            lean, root / "compiler", STUDIO_SPEC / "policy-library"
        )
        provider = {
            **endpoint,
            **declare_endpoint("serve", callers=["Consumer"]),
        }
        consumer_component = identity(
            "consumer-component.md",
            "component_declaration",
            id="C302",
            name="Consumer",
            parent="C300",
        )
        consumer = {
            **identity(
                "consumer.md",
                "declared_package_manifest",
                id="EP12",
                name="consume",
                owner="C302",
            ),
            **declare_endpoint("consume", ("C301", "serve")),
        }
        rows = [project, component, consumer_component, provider, consumer]
        p, c, e, warnings = compile_structure(model, rows)
        assert not warnings and set(e) == {"EP11", "EP12"}
        _check_formal_declarations(model, (p, c, e), rows, compiler, record)
        _check_formal_calls(model, (p, c, e), rows, compiler, record)
        local, bindings, consumer_findings = _check_realization(
            model_text, root, compiler, record
        )

    counts = {}
    for case in cases:
        counts[case["boundary"]] = counts.get(case["boundary"], 0) + 1
    return {
        "model_sha256": hashlib.sha256(model_text.encode()).hexdigest(),
        "counts": counts,
        "total_cases": len(cases),
        "cases": cases,
        "static_coverage": {
            "checked_source_instances": len(local["bindings"]),
            "compiler_code_units_located": bindings,
            "site_findings": len(consumer_findings),
        },
        "unknown": uncovered,
        "behavioral_proof": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--lean", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.model.read_text(), args.lean.resolve())
    with args.output.open("x") as output:
        json.dump(result, output, indent=2)
        output.write("\n")
    print(
        f"PASS {result['total_cases']} generated boundary cases; behavioral proof: none"
    )


if __name__ == "__main__":
    main()
