"""Compile the inert Project-authored declarations used by the DuckDB fixture."""

import json
import os
import re
import subprocess
import sys

from formal_spec_engine import RejectedSpec


def declare_endpoint(endpoint, dependency=None, *, wrong_solution=False, wrong_solution_type=False,
                     callers=None, call_request=None):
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
    caller_rule = ".any_component" if callers is None else (
        ".only [" + ", ".join(f".component {json.dumps(caller)}" for caller in callers) + "]"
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
    definition = " : Nat := 0" if wrong_solution_type else (
        " (_ : Contract.endpoint.input.parameters) : Contract.endpoint.output := { result := .success }"
    )
    solution = f"namespace Solution\n@[endpoint] def {solution_name}{definition}\nend Solution\n"
    return {"formal_contract": contract, "formal_solution": solution}


class LeanFixture:
    def __init__(self, lean, scratch, policy):
        self.lean = lean
        self.scratch = scratch
        self.scratch.mkdir()
        self.modules = {}
        report = self.scratch / "policy"
        subprocess.run([sys.executable, policy / "verify.py", lean, "--report-dir", report], check=True)
        self.env = {**os.environ, "LEAN_PATH": os.pathsep.join(
            (str(self.scratch), str(report / "runs/baseline")),
        )}

    def _check(self, module, source, *, save=False):
        path = self.scratch / f"{module}.lean"
        path.write_text(source)
        argv = [self.lean, "-DwarningAsError=true"]
        if save:
            argv.extend(("-o", f"{module}.olean"))
        result = subprocess.run([*argv, path.name], cwd=self.scratch, env=self.env, text=True,
                                capture_output=True)
        diagnostics = result.stdout + result.stderr
        if result.returncode == 1 and re.search(rf"^{re.escape(path.name)}:\d+:\d+: error", diagnostics, re.M):
            raise RejectedSpec(diagnostics.strip())
        result.check_returncode()
        return result.stdout

    def check_endpoint(self, identity, contract, solution):
        module = f"ProjectEndpoint{identity['id']}"
        assert module.isidentifier()
        owner, name = (json.dumps(identity[field]) for field in ("owner", "name"))
        check_solution = ""
        if solution is not None:
            check_solution = (
                f"run_cmd FormalSpec.check_endpoint_solutions (some {name})\n"
                "def expectedSolutionType := Contract.endpoint.input.parameters → Contract.endpoint.output\n"
                f"run_cmd FormalSpec.check_exact_solution_type `{module}.Solution.{identity['name']} "
f"`{module}.expectedSolutionType\n"
            )
        source = (
            "import PeerContracts\nimport SolutionEntry\n"
            "open Lean FormalSpec FormalSpec.Api\n"
            f"namespace {module}\n{contract}\n{solution or ''}\n"
            f"{check_solution}"
            f"def entry : ContractEntry := ⟨{owner}, Contract.access, Contract.endpoint, none⟩\n"
            f"#guard entry.contract.valid && entry.contract.input.endpoint == {name}\n"
            "#guard entry.contract.calls.all (fun call => entry.access.calls.contains call.target)\n"
            "#eval IO.println (Json.compress (toJson (entry.contract.calls.map fun call =>\n"
            "  (call.target.owner, call.target.name))))\n"
            f"end {module}\n"
        )
        output = self._check(module, source, save=True)
        self.modules[identity["id"]] = module, identity
        return {"calls": json.loads(output), "has_solution": solution is not None}

    def check_call(self, caller_id, target_id, principal):
        caller, _ = self.modules[caller_id]
        target, identity = self.modules[target_id]
        owner, name = (json.dumps(identity[field]) for field in ("owner", "name"))
        imports = "".join(f"import {module}\n" for module in dict.fromkeys((caller, target)))
        source = (
            f"{imports}open FormalSpec FormalSpec.Api\n"
            f"def selected : List CallDeclaration := {caller}.entry.contract.calls.filter (fun call =>\n"
            f"  call.target == ⟨{owner}, {name}⟩)\n"
            "#guard selected.length == 1\n"
            f"def call := selected.headD ⟨⟨{owner}, {name}⟩, Unit, Unit, none⟩\n"
            f"#guard call_admitted {caller}.entry {target}.entry (.component {json.dumps(principal)}) call\n"
            f"example : call.request = {target}.entry.contract.input.parameters := rfl\n"
            f"example : call.reply = {target}.entry.contract.output := rfl\n"
        )
        self._check(f"Check{caller_id}To{target_id}", source)
