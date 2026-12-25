"""Exercise locally authored Solutions and static Spec–Realization comparison."""

import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path

from ARCHITECTURE_C215.formal_spec_engine__shared import RejectedSpec
from ARCHITECTURE_C215.local_lean_compiler import LocalLeanCompiler
from formal_spec_fixture import declare_endpoint
from verify_local import verify_local


def _identity(source, template, **identity):
    return {
        "source": source,
        "status": "active",
        "template": template,
        "identity": identity,
    }


def _endpoint(identifier, owner, name, **sections):
    row = _identity(
        identifier + ".md",
        "declared_package_manifest",
        id=identifier,
        owner=owner,
        name=name,
    )
    return {**row, **(sections or declare_endpoint(name))}


def snapshot(root):
    rows = [
        _identity(
            "project.md",
            "project_declaration",
            id="C300",
            name="Verification Project",
        )
    ]
    for identifier, name in (("C301", "Provider"), ("C302", "Consumer")):
        rows.append(
            _identity(
                identifier + ".md",
                "component_declaration",
                id=identifier,
                name=name,
                parent="C300",
                parameters={
                    "order": {"ordered": False},
                    "execution": "In-Process",
                },
            )
        )
    provider = _endpoint(
        "EP11",
        "C301",
        "serve",
        **declare_endpoint("serve", callers=["Consumer"]),
    )
    consumer = _endpoint(
        "EP12",
        "C302",
        "consume",
        **declare_endpoint("consume", ("C301", "serve")),
    )
    consumer["formal_contract"] = consumer["formal_contract"].replace(
        "  calls := [⟨",
        '  imports := [.module "provider.service.serve"]\n  calls := [⟨',
        1,
    )
    rows.extend((provider, consumer, _endpoint("EP13", "C301", "secret")))
    bindings = []
    for module, text, units in (
        (
            "provider.service",
            "def serve():\n    return True\n\ndef secret():\n    return False\n",
            (("EP11", "serve"), ("EP13", "secret")),
        ),
        (
            "consumer.engine",
            """from provider.service import serve as allowed, secret as denied

def consume(callback):
    allowed()
    denied()
    callback()
""",
            (("EP12", "consume"),),
        ),
    ):
        path = Path(*module.split(".")).with_suffix(".py")
        (root / path.parent).mkdir()
        source = text.encode("utf-8")
        (root / path).write_bytes(source)
        bindings.extend(
            {
                "endpoint_id": endpoint,
                "path": path.as_posix(),
                "module": module,
                "unit": name,
                "sha256": hashlib.sha256(source).hexdigest(),
            }
            for endpoint, name in units
        )
    return {
        "component_folders": {"C301": "provider", "C302": "consumer"},
        "declarations": rows,
        "bindings": bindings,
        "exports": [
            {
                "name": "provider.service.serve",
                "owner": "C301",
                "callers": ["C302"],
            }
        ],
    }


def check_graph_mutations(compiler):
    identity = {"id": "EP91", "owner": "C302", "name": "consume"}
    original = declare_endpoint("consume", ("C301", "serve"))
    solution = original["formal_solution"]
    proof = solution.index("theorem conforms_contract")

    branch_contract = original["formal_contract"].replace(
        '.call "consume" Unit', '.call "consume" Bool'
    )
    branched = (
        solution.replace(
            "def consume (_ : Contract.endpoint.input.parameters)",
            "def consume (request : Contract.endpoint.input.parameters)",
        )
        .replace(
            " :=\n  .call (.invoke",
            " :=\n  if !request then\n    .call (.respond .report { result := .success }) fun _ => .finish []\n"
            "  else .call (.invoke",
        )
        .replace(
            "  simp [consume, LocalSolution.conforms",
            "  cases request <;> simp [consume, LocalSolution.conforms",
        )
    )
    compiler.check_endpoint(identity, branch_contract, branched)
    try:
        compiler.check_endpoint(
            identity,
            branch_contract,
            branched.replace(
                ".call (.respond .report { result := .success }) fun _ => .finish []",
                ".finish []",
            ),
        )
    except RejectedSpec as issue:
        assert "unsolved goals" in str(issue), issue
    else:
        raise AssertionError("Accepted a missing reply on one Solution branch")

    database = "Anechoic.LocalDatabase.DatabaseReply"
    database_contract = original["formal_contract"].replace(
        "Reply (CallError Failure) Warning", f"{database} String"
    )
    database_contract = database_contract.replace(
        'Reply.typed_errors (.invalid_input "Invalid fixture request")',
        f"{database}.typed_errors String",
    )
    database_solution = solution.replace(
        "Reply (CallError Failure) Warning", f"{database} String"
    ).replace(
        ".report",
        ".database",
    )
    compiler.check_endpoint(identity, database_contract, database_solution)
    try:
        compiler.check_endpoint(
            identity,
            database_contract,
            database_solution.replace(
                ".respond .database observed",
                '.respond .database { result := .ok "invented" }',
            ).replace("fun observed =>", "fun _ =>"),
        )
    except RejectedSpec as issue:
        assert "unsolved goals" in str(issue), issue
    else:
        raise AssertionError("Accepted success after a failed database reply")

    for title, mutated, diagnostic in (
        (
            "missing proof",
            solution[:proof] + "end Solution\n",
            "conforms_contract",
        ),
        (
            "undeclared call",
            solution.replace('"serve"', '"secret"'),
            "unsolved goals",
        ),
        (
            "unexpected effect",
            solution.replace(".finish []", '.finish [.write_db "foreign"]'),
            "unsolved goals",
        ),
        (
            "missing reply",
            solution.replace(
                ".call (.respond .report observed) fun _ => .finish []",
                ".finish []",
            ),
            "unsolved goals",
        ),
        (
            "success after failed call",
            solution.replace("fun observed =>", "fun _ =>").replace(
                ".respond .report observed",
                ".respond .report { result := .success }",
            ),
            "unsolved goals",
        ),
        (
            "invented axiom",
            solution[:proof]
            + "axiom conforms_contract (request : Unit) : LocalSolution.conforms Contract.endpoint (consume request)\n"
            "end Solution\n",
            "cannot use axiom",
        ),
    ):
        try:
            compiler.check_endpoint(
                identity, original["formal_contract"], mutated
            )
        except RejectedSpec as failure:
            assert diagnostic in str(failure), (title, failure)
        else:
            raise AssertionError(f"Accepted {title}")

    _check_write_without_receipt(compiler, identity)


def _check_write_without_receipt(compiler, identity):
    write_contract = (
        declare_endpoint("consume")["formal_contract"]
        .replace(
            "  side_effects := .none",
            "  side_effects := .from_access (.db .rw)",
        )
        .replace(
            "def access : Api.Access where\n",
            'def access : Api.Access where\n  imports := [.db_adapter .rw]\n  db.rw := ["canon.mrt_model"]\n',
        )
    )
    for reported_effects in ('[.write_db "canon.mrt_model"]', "[]"):
        unobserved_write = f"""namespace Solution
@[endpoint] def consume (_ : Unit) : LocalSolution.Body Contract.endpoint.output :=
  .call (.respond .report {{ result := .success }}) fun _ => .finish {reported_effects}
end Solution
"""
        try:
            compiler.check_endpoint(identity, write_contract, unobserved_write)
        except RejectedSpec as issue:
            assert "Unverified Solution effects" in str(issue), issue
        else:
            raise AssertionError(
                "Accepted a declared write without a matching commit receipt"
            )


def check_realization(receipt):
    assert set(receipt["formal_specs"]) == {"EP11", "EP12", "EP13"}, receipt[
        "spec_warnings"
    ]
    rows = [
        row
        for row in receipt["realization"]["findings"]
        if row["endpoint_id"] == "EP12"
    ]
    actual = {
        (row["kind"], row["line"], row["column"], row["status"])
        for row in rows
    }
    assert actual == {
        ("import", 1, 29, "admitted"),
        ("import", 1, 47, "violation"),
        ("call", 4, 4, "admitted"),
        ("call", 5, 4, "violation"),
        ("call", 6, 4, "unverified"),
    }, rows
    return rows


def check_split_sections(compiler):
    identity = {"id": "EP92", "owner": "C301", "name": "serve"}
    fixture = declare_endpoint("serve")
    _, combined = fixture["formal_contract"].split("namespace Contract\n", 1)
    access, contract = combined.removesuffix("end Contract\n").split(
        "def endpoint :", 1
    )
    contract = "def serve :" + contract.replace(
        "ApcContract", "endpoint_contract"
    )
    solution = fixture["formal_solution"].replace(
        "Contract.endpoint", "Contract.serve"
    )
    compiler.check_endpoint(identity, contract, solution, access=access)
    http_contract = (
        contract.replace("endpoint_contract", "HttpContract")
        + '  method := "GET"\n  path := "/serve"\n'
    )
    compiler.check_endpoint(
        identity,
        http_contract,
        solution.replace(
            "Contract.serve.output", "Contract.serve.toApcContract.output"
        ),
        access=access,
    )

    for actual_access, actual_contract, diagnostic in (
        (
            access + "def extra := ()\n",
            contract,
            "Formal Access must define exactly",
        ),
        (
            access.replace("def access", "def permissions"),
            contract,
            "Formal Access must define exactly",
        ),
        (access, "", "Formal Contract must define exactly"),
        (
            access,
            contract + contract.replace("def serve", "def extra"),
            "Formal Contract must define exactly",
        ),
        (
            access,
            contract + "axiom undocumented : True\n",
            "Formal Contract must contain only definitions",
        ),
    ):
        try:
            compiler.check_endpoint(
                identity, actual_contract, solution, access=actual_access
            )
        except RejectedSpec as issue:
            assert diagnostic in str(issue), issue
        else:
            raise AssertionError(f"Expected {diagnostic}")


def negative_snapshot(original):
    changed = deepcopy(original)
    provider = next(
        row
        for row in changed["declarations"]
        if row["identity"]["id"] == "EP11"
    )
    provider["formal_solution"] = declare_endpoint(
        "serve", wrong_solution_type=True
    )["formal_solution"]
    return changed


def check_binding_coverage(model, original, root, compiler):
    def verify(bindings, **scope):
        return verify_local(
            model, {**original, "bindings": bindings, **scope}, root, compiler
        )["realization"]

    missing = verify([])
    assert missing["bound_endpoints"] == {}, missing
    assert [
        (row["endpoint_id"], row["status"], row["reason"])
        for row in missing["findings"]
    ] == [
        (identifier, "unverified", "Required Endpoint has no source binding")
        for identifier in ("EP11", "EP12", "EP13")
    ], missing

    provider = next(
        row for row in original["bindings"] if row["endpoint_id"] == "EP11"
    )
    isolated = verify([provider], required_endpoints=["EP11"])
    assert (
        isolated["required_endpoints"] == ["EP11"]
        and isolated["findings"] == []
    ), isolated
    assert (
        isolated["bound_endpoints"]["EP11"]["sha256"] == provider["sha256"]
    ), isolated

    path = root / provider["path"]
    source = path.read_bytes()
    changed = source.replace(b"return True", b"return False", 1)
    assert changed != source
    try:
        for code in (source, changed):
            path.write_bytes(code)
            binding = {**provider, "sha256": hashlib.sha256(code).hexdigest()}
            report = verify_local(
                model,
                {
                    **original,
                    "bindings": [binding],
                    "required_endpoints": ["EP11"],
                },
                root,
                compiler,
            )
            assert report["realization"]["findings"] == [], report
            assert (
                report["realization"]["bound_endpoints"]["EP11"]["sha256"]
                == binding["sha256"]
            ), report
            assert (
                report["implementation_behavior"]["status"] == "unverified"
            ), report
    finally:
        path.write_bytes(source)

    duplicate = verify([provider, provider], required_endpoints=["EP11"])
    assert duplicate["bound_endpoints"] == {}, duplicate
    assert any(
        row["reason"] == "Required Endpoint has multiple source bindings"
        for row in duplicate["findings"]
    ), duplicate

    for scope, diagnostic in (
        (
            ["EP99"],
            "Required Endpoint is missing from the published Structure",
        ),
        ([], "No Endpoints in the required realization scope"),
    ):
        receipt = verify([], required_endpoints=scope)
        assert [
            (row["status"], row["reason"]) for row in receipt["findings"]
        ] == [
            ("unverified", diagnostic),
        ], receipt


def run_controls(model, destination, compiler):
    root = destination / "source"
    root.mkdir(parents=True)
    original = snapshot(root)
    with (destination / "snapshot.json").open("x") as document:
        json.dump(original, document, indent=2)
    positive = verify_local(model, original, root, compiler)
    assert set(positive["realization"]["bound_endpoints"]) == {
        "EP11",
        "EP12",
        "EP13",
    }
    negative = verify_local(model, negative_snapshot(original), root, compiler)
    check_realization(positive)
    assert set(negative["formal_specs"]) == {"EP13"}, negative["spec_warnings"]
    assert {row["endpoint_id"] for row in negative["spec_warnings"]} == {
        "EP11",
        "EP12",
    }
    assert any(
        row["endpoint_id"] == "EP12" and row["status"] == "unverified"
        for row in negative["realization"]["findings"]
    )

    missing_solution = deepcopy(original)
    provider = next(
        row
        for row in missing_solution["declarations"]
        if row["identity"]["id"] == "EP11"
    )
    del provider["formal_solution"]
    missing = verify_local(model, missing_solution, root, compiler)
    assert set(missing["formal_specs"]) == {"EP13"}, missing["spec_warnings"]
    assert any(
        row["endpoint_id"] == "EP11"
        and row["diagnostic"]
        == "Expected a Formal Contract and Formal Solution"
        for row in missing["spec_warnings"]
    ), missing["spec_warnings"]

    stale = deepcopy(original)
    consumer_binding = next(
        row for row in stale["bindings"] if row["endpoint_id"] == "EP12"
    )
    consumer_binding["sha256"] = "foreign"
    stale_result = verify_local(model, stale, root, compiler)
    assert [
        (row["status"], row["reason"])
        for row in stale_result["realization"]["findings"]
        if row["endpoint_id"] == "EP12"
    ] == [
        (
            "unverified",
            "Source hash changed or Code Unit does not resolve uniquely",
        )
    ]

    check_graph_mutations(compiler)
    check_split_sections(compiler)
    check_binding_coverage(model, original, root, compiler)
    for key, evidence in (
        ("positive", positive),
        ("negative", negative),
        ("stale", stale_result),
    ):
        with (destination / f"{key}.json").open("x") as report:
            report.write(json.dumps(evidence, indent=2) + "\n")
    print("PASS local Solution graphs, failure propagation and effect checks")
    print(
        "PASS provider and caller permissions, dynamic sites, binding coverage, and dependent exclusion"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--lean", type=Path, required=True)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    policy = (
        repo
        / "_anechoic_anechoic/ENGINE_STUDIO_C200/_SPEC/FORMAL_LEAN/policy-library"
    )
    args.destination.mkdir(parents=True, exist_ok=False)
    compiler = LocalLeanCompiler(
        args.lean.resolve(), args.destination / "architecture", policy
    )
    run_controls(args.model.read_text(), args.destination, compiler)


if __name__ == "__main__":
    main()
