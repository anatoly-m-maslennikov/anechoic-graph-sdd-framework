"""Request pinned formal verification from the Spec Engine Runtime."""

from contextlib import closing

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
)


def _request(operation, **arguments):
    with closing(
        JsonLineClient(
            "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.formal_runtime",
            name="Formal verification",
        )
    ) as client:
        reply = client.request(
            {"operation": operation, "arguments": arguments}
        )
    if isinstance(reply, dict):
        if set(reply) == {"result"} and isinstance(reply["result"], dict):
            return reply["result"]
        if set(reply) == {"error"} and isinstance(reply["error"], str):
            raise ValueError(reply["error"])
    raise RuntimeError("Invalid formal verification response")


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
    return _request(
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
    result = _request("read_http_contract", source=source, api=api)
    if set(result) != {"claim", "observed", "extra"}:
        raise RuntimeError("Invalid HTTP Contract response")
    return result["claim"], result["observed"], result["extra"]


def generate_framing_cases(root, component_id, manifest, solution):
    return _request(
        "generate_framing_cases",
        root=str(root),
        component_id=component_id,
        manifest=manifest,
        solution=solution,
    )
