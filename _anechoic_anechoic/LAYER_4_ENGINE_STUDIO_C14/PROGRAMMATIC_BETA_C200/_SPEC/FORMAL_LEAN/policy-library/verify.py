"""Compile the pilot Specs and reject independently introduced contradictions."""
import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
BACKEND = "FormalSpecBackend"
MANIFEST = "ModelCompilerManifest"
SOLUTION = "ModelCompilerSolution"
CHECKS = "SpecConsistency"
IDEMPOTENCY = "IdempotencyControl"
POLICY_MODULES = tuple(line.split()[1].replace(".", "/")
                       for line in (ROOT / "ContractPolicies.lean").read_text().splitlines()
                       if line.startswith("import Policies."))
MODULES = (BACKEND, *POLICY_MODULES, "ContractPolicies", MANIFEST, SOLUTION, CHECKS,
           "Policies/DeclaredBehavior", "CheckDeclaredBehavior", "PilotGuarantees", "ModelEngineChecks", IDEMPOTENCY, "IdempotencyCounterexample", "FixturePolicy", "ExtensionControl")
READS = 'read_via_db_adapter_ro := ["Staged Model Manifests", "Staged Templates"]'
MUTATIONS = [
    ("undeclared_call", MANIFEST,
     "allowed_calls := [.read_staged, .compile_model, .publish_model]",
     "allowed_calls := [.read_staged, .compile_model]", CHECKS, "solution_respects_boundary"),
    ("read_outside_scope", MANIFEST, READS, 'read_via_db_adapter_ro := ["Staged Model Manifests"]',
     CHECKS, "solution_respects_db_scope"),
    ("undeclared_effect", MANIFEST, "side_effects := [.write_new_model_to_db]", "side_effects := []",
     CHECKS, "solution_respects_contract_effects"),
    ("incompatible_endpoint_output", SOLUTION,
     "(staged : StagedInputs) : Endpoint (Option ValidatedCandidate)",
     "(staged : StagedInputs) : Endpoint (Option StagedInputs)", SOLUTION, "Application type mismatch"),
    ("wrong_invalid_input_status", "Policies/ErrorMapping",
     '| .invalid_input => (400, "invalid_input")', '| .invalid_input => (500, "invalid_input")',
     CHECKS, "input_error_policy"),
    ("wrong_internal_error_code", "Policies/ErrorMapping",
     '| .internal_error => (500, "internal_error")', '| .internal_error => (500, "invalid_input")',
     CHECKS, "internal_error_policy"),
    ("failed_with_zero_errors", "Policies/ErrorStatus", "if report.errors.isEmpty then .done else .failed",
     "if report.errors.isEmpty then .failed else .done", "Policies/ErrorStatus", "Report.failed_iff_errors"),
    ("unhandled_compile_outcome", SOLUTION, "        | none => .finish []\n", "",
     SOLUTION, "Missing cases"),
    ("done_without_commit", SOLUTION,
     "        | some candidate =>\n          .call (.publish basis candidate) fun _ =>\n"
     "            .finish [.write_new_model_to_db]",
     "        | some _ => .finish []", CHECKS, "solution_success_is_real"),
    ("false_idempotency", IDEMPOTENCY, "apply_request := fun _ input => input",
     "apply_request := fun state input => state + input", IDEMPOTENCY, "repeat_preserves_state"),
    ("bare_endpoint_wrong_reply", IDEMPOTENCY, "output := Report Empty String", "output := Nat",
     IDEMPOTENCY, "output_is_report"),
    ("discard_reported_errors", BACKEND, "| .error errors => ⟨⟨errors.to_list, warnings⟩, effects⟩",
     "| .error _ => ⟨⟨[], warnings⟩, effects⟩", "Policies/ErrorDelivery", "Graph.error_is_returned"),
    ("elapsed_operation_deadline", SOLUTION, "[.completion_event, .native_db_abort]",
     "[.completion_event, .elapsed_operation_deadline]", "PilotGuarantees", "respects_operation_mechanisms"),
    ("custom_application_rollback", SOLUTION, "[.completion_event, .native_db_abort]",
     "[.completion_event, .application_compensation]", "PilotGuarantees", "respects_operation_mechanisms"),
]

def compile_case(lean, directory, mutation=None):
    directory.mkdir()
    for module in MODULES:
        name = f"{module}.lean"
        source = (ROOT / name).read_text()
        if mutation and module == mutation[1]:
            _, _, old, new, _, _ = mutation
            if source.count(old) != 1:
                raise ValueError(f"{mutation[0]} requires one exact source match in {name}")
            source = source.replace(old, new)
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)
    environment = {**os.environ, "LEAN_PATH": str(directory)}
    for module in MODULES:
        result = subprocess.run([lean, "-DwarningAsError=true", "-o", f"{module}.olean", f"{module}.lean"],
                                cwd=directory, env=environment, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT)
        (directory / f"{module}.log").write_text(result.stdout)
        if result.returncode:
            return module, result.stdout
    return None, ""

def matches_obligation(directory, module, target, log):
    if target == "Application type mismatch":
        return target in log and "ValidatedCandidate" in log
    if target == "Missing cases":
        return target in log and "none" in log
    if target == "repeat_preserves_state":
        return "Type mismatch" in log and "initial + first + later" in log
    if target == "output_is_report":
        return "replace_contract.output" in log and "Report Empty String" in log

    lines = (directory / f"{module}.lean").read_text().splitlines()
    if target == "respects_operation_mechanisms":
        first = next(i for i, line in enumerate(lines, 1) if line.lstrip().startswith(f"{target} :="))
        last = next(i for i, line in enumerate(lines, 1) if line.lstrip().startswith("has_confirmed_effects :="))
    else:
        names = (f"theorem {target}", f"theorem {target.split('.')[-1]}")
        first = next(i for i, line in enumerate(lines, 1)
                     if any(line == name or line.startswith(name + " ") for name in names))
        declarations = ("private ", "theorem ", "structure ", "def ")
        last = next((i for i, line in enumerate(lines, 1)
                     if i > first and line.startswith(declarations)), len(lines) + 1)
    diagnostics = re.findall(rf"{Path(module).name}\.lean:(\d+):\d+: error", log)
    return any(first <= int(line) < last for line in diagnostics)


def check_mutation(lean, receipt, mutation):
    name, _, _, _, rejected_module, target = mutation
    directory = receipt / name
    module, log = compile_case(lean, directory, mutation)
    if module != rejected_module or not matches_obligation(directory, module, target, log):
        raise RuntimeError(f"{name} did not fail at {target}: {log}")
    print(f"CAUGHT {name}: {target}", flush=True)
    return {"contradiction": name, "rejected_at": target, "log": f"runs/{name}/{module}.log"}


def check_policy_atoms(lean, directory):
    atoms = sorted((ROOT.parents[2] / "01_draft").glob("*-SPEC-BEHAVIOR_POLICY--*.md"))
    if not atoms:
        raise ValueError("Missing Programmatic Beta Behavior Policy Atoms")
    marker = "\n## Formal Policy\n\n```lean\n"
    covered = []
    environment = {**os.environ, "LEAN_PATH": str(directory)}
    for atom in atoms:
        body = atom.read_text()
        if body.count(marker) != 1:
            raise ValueError(f"{atom}: expected one Formal Policy Lean block")
        code, closing, after = body.split(marker, 1)[1].partition("\n```")
        if not closing or after.strip():
            raise ValueError(f"{atom}: expected a closed Lean block and end of Atom")
        imports = [line for line in code.splitlines() if line.startswith("import Policies.")]
        if len(imports) != 1:
            raise ValueError(f"{atom}: expected one Behavior Policy module import")
        covered.extend(imports)
        path = directory / (atom.stem + ".lean")
        path.write_text(code + "\n")
        with (directory / (atom.stem + ".log")).open("w") as log:
            subprocess.run([lean, "-DwarningAsError=true", path.name], cwd=directory,
                           env=environment, stdout=log, stderr=subprocess.STDOUT, check=True)
    expected = [f"import {module.replace('/', '.')}" for module in (*POLICY_MODULES, "Policies/DeclaredBehavior")]
    if len(atoms) != len(expected) or sorted(covered) != sorted(expected):
        raise ValueError("Expected one Behavior Policy Atom per Programmatic Beta policy module")
    print(f"PASS {len(atoms)} Behavior Policy Atoms", flush=True)


def verify(lean, root, mutations):
    receipt = root / "runs"
    receipt.mkdir()
    failed_module, failure = compile_case(lean, receipt / "baseline")
    if failed_module is not None:
        raise RuntimeError(f"{failed_module} failed to compile:\n{failure}")
    check_policy_atoms(lean, receipt / "baseline")
    print("PASS Model Compiler guarantees, idempotency control, and independent policy extension", flush=True)
    if mutations:
        with ThreadPoolExecutor(max_workers=2) as pool:
            rows = list(pool.map(lambda mutation: check_mutation(lean, receipt, mutation), MUTATIONS))
        (root / "results.json").write_text(json.dumps(rows, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path)
    parser.add_argument("--mutations", action="store_true")
    parser.add_argument("--report-dir", type=Path)
    args = parser.parse_args()
    lean = args.lean.resolve()
    if args.report_dir is not None:
        root = args.report_dir.resolve()
        root.mkdir()
        verify(lean, root, args.mutations)
    else:
        with TemporaryDirectory(prefix="lean-policies-") as directory:
            verify(lean, Path(directory), args.mutations)


if __name__ == "__main__":
    main()
