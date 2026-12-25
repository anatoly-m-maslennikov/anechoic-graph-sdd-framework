"""Local Lean elaboration and Contract checks for C215."""

import json
import os
import re
import subprocess
import sys
from functools import partial

from .formal_spec_engine__shared import RejectedSpec

_lean_string = partial(json.dumps, ensure_ascii=False)


class LocalLeanCompiler:
    def __init__(self, lean, scratch, policy):
        self.lean = lean
        self.scratch = scratch
        self.scratch.mkdir()
        self.modules = {}
        report = self.scratch / "policy"
        subprocess.run(
            [
                sys.executable,
                "-B",
                policy / "verify.py",
                lean,
                "--report-dir",
                report,
            ],
            check=True,
        )
        self.env = {
            **os.environ,
            "LEAN_PATH": os.pathsep.join(
                (str(self.scratch), str(report / "runs/baseline")),
            ),
        }

    def _check(self, module, source, *, save=False):
        path = self.scratch / f"{module}.lean"
        path.write_text(source)
        argv = [self.lean, "-DwarningAsError=true"]
        if save:
            argv.extend(("-o", f"{module}.olean"))
        result = subprocess.run(
            [*argv, path.name],
            cwd=self.scratch,
            env=self.env,
            text=True,
            capture_output=True,
        )
        diagnostics = result.stdout + result.stderr
        if result.returncode == 1 and re.search(
            rf"^{re.escape(path.name)}:\d+:\d+: error", diagnostics, re.M
        ):
            raise RejectedSpec(diagnostics.strip())
        result.check_returncode()
        return result.stdout

    def check_endpoint(
        self,
        identity,
        contract,
        solution,
        *,
        component_endpoints=None,
        access=None,
    ):
        module = f"ProjectEndpoint{identity['id']}"
        assert module.isidentifier()
        self.modules.pop(identity["id"], None)
        (self.scratch / f"{module}.olean").unlink(missing_ok=True)
        owner, name = (
            _lean_string(identity[field]) for field in ("owner", "name")
        )
        contract_definition = "Contract.endpoint"
        proof_definition = "Solution.conforms_contract"
        declared_names = [identity["name"]]
        if component_endpoints is not None or access is not None:
            if not identity["name"].isidentifier():
                raise RejectedSpec(
                    "A direct Endpoint needs a Lean declaration name"
                )
            member = identity["name"]
            contract_definition = f"Contract.«{member}»"
            if component_endpoints is not None:
                proof_definition = f"Solution.«{member}».conforms_contract"
                declared_names = component_endpoints
        names = ", ".join(_lean_string(item) for item in declared_names)
        if access is not None:
            contract = (
                f'run_cmd _root_.FormalSpec.check_section_definitions "Formal Access" {_lean_string(access)} ["access"]\n'
                f'run_cmd _root_.FormalSpec.check_section_definitions "Formal Contract" {_lean_string(contract)} [{names}]\n'
                f"namespace Contract\n{access}\n{contract}\nend Contract\n"
                f"def checked_contract := endpointBase% {contract_definition}\n"
            )
            contract_definition = "checked_contract"
        check_solution = ""
        if solution is not None:
            check_solution = (
                f"run_cmd _root_.FormalSpec.check_endpoint_solutions (some [{names}])\n"
                f"run_cmd _root_.FormalSpec.LocalSolution.verify `{module}.{contract_definition} "
                f"(Name.str `{module}.Solution {name}) `{module}.{proof_definition}\n"
            )
        source = (
            "import LocalSolution\n"
            "open Lean FormalSpec FormalSpec.Api\n"
            f"namespace {module}\n{contract}\n{solution or ''}\n"
            f"{check_solution}"
            f"def entry : ContractEntry := ⟨{owner}, Contract.access, {contract_definition}, none⟩\n"
            f"run_cmd _root_.FormalSpec.LocalSolution.assert_closed `{module}.entry\n"
            f"#guard entry.access.valid && entry.contract.valid && entry.contract.input.endpoint == {name}\n"
            "#guard entry.contract.calls.all (fun call => entry.access.calls.contains call.target)\n"
            'private def modeName : AccessMode → String | .ro => "ro" | .rw => "rw"\n'
            "#eval IO.println (Json.compress (Json.mkObj [\n"
            '  ("calls", toJson (entry.contract.calls.map fun call => (call.target.owner, call.target.name))),\n'
            '  ("declared_imports", toJson (entry.access.imports.map fun permission => match permission with\n'
            '    | .db_adapter mode => ("db_adapter", modeName mode)\n'
            '    | .file_adapter mode => ("file_adapter", modeName mode)\n'
            '    | .module moduleName => ("module", moduleName))),\n'
            '  ("declared_peer_access", toJson (entry.access.calls.map fun target => (target.owner, target.name)))]))\n'
            f"end {module}\n"
        )
        output = self._check(module, source, save=True)
        try:
            checked_access = json.loads(output)
        except json.JSONDecodeError as issue:
            raise RejectedSpec(
                f"Unexpected Lean evidence for {identity['id']}: {issue.msg}"
            ) from issue
        if not isinstance(checked_access, dict) or checked_access.keys() != {
            "calls",
            "declared_imports",
            "declared_peer_access",
        }:
            raise RejectedSpec(
                f"Unexpected Lean evidence shape for {identity['id']}"
            )
        self.modules[identity["id"]] = module, identity
        return {**checked_access, "has_solution": solution is not None}

    def check_call(self, caller_id, target_id, principal):
        caller, _ = self.modules[caller_id]
        target, identity = self.modules[target_id]
        owner, name = (
            _lean_string(identity[field]) for field in ("owner", "name")
        )
        imports = "".join(
            f"import {module}\n" for module in dict.fromkeys((caller, target))
        )
        source = (
            f"{imports}open FormalSpec FormalSpec.Api\n"
            f"def selected : List CallDeclaration := {caller}.entry.contract.calls.filter (fun call =>\n"
            f"  call.target == ⟨{owner}, {name}⟩)\n"
            "#guard selected.length == 1\n"
            f"def call := selected.headD ⟨⟨{owner}, {name}⟩, Unit, Unit, none⟩\n"
            f"#guard call_admitted {caller}.entry {target}.entry (.component {_lean_string(principal)}) call\n"
            f"example : call.request = {target}.entry.contract.input.parameters := rfl\n"
            f"example : call.reply = {target}.entry.contract.output := rfl\n"
        )
        self._check(f"Check{caller_id}To{target_id}", source)

    @staticmethod
    def _export_catalog(exports, principals):
        rules = []
        for export in exports:
            if export["owner"] not in principals:
                raise RejectedSpec(
                    f"Import export has an unknown owner: {export['owner']}"
                )
            if any(caller not in principals for caller in export["callers"]):
                raise RejectedSpec(
                    f"Import export has an unknown caller: {export['name']}"
                )
            callers = ", ".join(
                f".component {_lean_string(principals[caller])}"
                for caller in export["callers"]
            )
            rules.append(
                f"⟨{_lean_string(export['owner'])}, .module {_lean_string(export['name'])}, .only [{callers}]⟩"
            )
        return "[" + ", ".join(rules) + "]"

    def check_imports(self, caller_id, exports, principals):
        caller, identity = self.modules[caller_id]
        catalog = self._export_catalog(exports, principals)
        self._check(
            f"Imports{caller_id}",
            f"import {caller}\n"
            "open FormalSpec.Api\n"
            f"def providers : List ImportExport := {catalog}\n"
            f"#guard peer_imports_compatible providers (.component {_lean_string(principals[identity['owner']])}) "
            f"{caller}.entry.access\n",
        )

    def check_import(self, caller_id, target, owner, exports, principals):
        caller, identity = self.modules[caller_id]
        permission = f".module {_lean_string(target)}"
        if not any(
            export["owner"] == owner and export["name"] == target
            for export in exports
        ):
            raise RejectedSpec(
                f"No published export for {target} from {owner}"
            )
        catalog = self._export_catalog(exports, principals)
        self._check(
            f"Import{caller_id}",
            f"import {caller}\n"
            "open FormalSpec.Api\n"
            f"def providers : List ImportExport := {catalog}\n"
            f"#guard {caller}.entry.access.imports.contains ({permission})\n"
            f"#guard import_admitted providers (.component {_lean_string(principals[identity['owner']])}) "
            f"({permission})\n",
        )
