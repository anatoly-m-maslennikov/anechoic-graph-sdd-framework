"""Request pinned formal verification from the Spec Engine Runtime."""

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    formal_spec_request,
)


def verify_formal_chain(
    root,
    component_id,
    manifest,
    contract=None,
    solution=None,
    *,
    action=None,
    lean="lean",
):
    return formal_spec_request(
        "verify_formal_chain",
        root=str(root),
        component_id=component_id,
        manifest=manifest,
        contract=contract,
        solution=solution,
        action=action,
        lean=str(lean),
    )


def read_http_contract(source, api):
    result = formal_spec_request("read_http_contract", source=source, api=api)
    if set(result) != {"claim", "observed", "extra"}:
        raise RuntimeError("Invalid HTTP Contract response")
    return result["claim"], result["observed"], result["extra"]


def generate_framing_cases(root, component_id, manifest, solution):
    return formal_spec_request(
        "generate_framing_cases",
        root=str(root),
        component_id=component_id,
        manifest=manifest,
        solution=solution,
    )
