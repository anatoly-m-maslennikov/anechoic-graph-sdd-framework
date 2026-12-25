"""Compile the inert Project-authored declarations used by the DuckDB fixture."""

import json


def declare_endpoint(
    endpoint,
    dependency=None,
    *,
    wrong_solution=False,
    wrong_solution_type=False,
    callers=None,
    call_request=None,
):
    """Fixture authoring only. The checked call targets come from the Lean Contract."""
    call = ""
    calls = "  calls := []\n"
    request = "Unit"
    reply = "Reply (CallError Failure) Warning"
    if dependency is not None:
        owner, name = dependency
        target = f"⟨{json.dumps(owner)}, {json.dumps(name)}⟩"
        call = f"  calls := [⟨{target}, {call_request or request}, {reply}, none⟩]\n"
        calls = f"  calls := [{target}]\n"
    caller_rule = (
        ".any_component"
        if callers is None
        else (
            ".only ["
            + ", ".join(
                f".component {json.dumps(caller)}" for caller in callers
            )
            + "]"
        )
    )
    contract = (
        "namespace Contract\n"
        f"def access : Api.Access where\n{calls}"
        "def endpoint : ApcContract access where\n"
        f"  input := .call {json.dumps(endpoint)} {request}\n"
        f"  output := {reply}\n"
        '  typed_errors := Reply.typed_errors (.invalid_input "Invalid fixture request")\n'
        "  side_effects := .none\n"
        f"  caller := {caller_rule}\n{call}"
        "end Contract\n"
    )
    solution_name = "wrong_endpoint" if wrong_solution else endpoint
    definition = (
        " : Nat := 0"
        if wrong_solution_type
        else (
            " (_ : Contract.endpoint.input.parameters) : Contract.endpoint.output := { result := .success }"
        )
    )
    proof = ""
    if dependency is not None and not wrong_solution_type:
        definition = (
            " (_ : Contract.endpoint.input.parameters) : LocalSolution.Body Contract.endpoint.output :=\n"
            f"  .call (.invoke {target} (.report : LocalSolution.ReplyShape ({reply})) "
            f"(show {call_request or request} from "
            f"{'0' if call_request == 'Nat' else '()'})) fun observed =>\n"
            "    .call (.respond .report observed) fun _ => .finish []"
        )
        proof = (
            f"theorem conforms_contract (request : Contract.endpoint.input.parameters) :\n"
            f"    LocalSolution.conforms Contract.endpoint ({solution_name} request) := by\n"
            f"  simp [{solution_name}, LocalSolution.conforms, LocalSolution.follows_replies, Contract.endpoint]\n"
        )
    solution = f"namespace Solution\n@[endpoint] def {solution_name}{definition}\n{proof}end Solution\n"
    return {"formal_contract": contract, "formal_solution": solution}
