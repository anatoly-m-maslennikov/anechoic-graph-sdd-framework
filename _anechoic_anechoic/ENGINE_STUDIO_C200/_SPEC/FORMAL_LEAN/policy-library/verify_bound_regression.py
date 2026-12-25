"""Pilot the AN-S-5422-derived receipt rule on Active AN-S-5847@1's HTTP 400 theorem."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess

from studio_atoms import STUDIO, by_id, status
from verify import BACKEND, ERROR_POLICY, ROOT, lean_section

ATOM_ID = "AN-S-5847"
REVISION = 1
OBLIGATION = "CallError.invalid_input_http"
OTHER_OBLIGATION = "CallError.internal_error_http"
DIAGNOSTIC = re.compile(r"^([^\n]+\.lean):(\d+):\d+: error(?:\([^\n]*\))?: (.*)$", re.M)


def digest(content):
    return sha256(content).hexdigest()


def source_digest(sources):
    manifest = {key: digest(value) for key, value in sources.items()}
    return digest(json.dumps(manifest, sort_keys=True).encode())


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Regression mutation needs exactly one source match: {old!r}")
    return source.replace(old, new)


def classify(module, code, log, source):
    if code != 1 or module != ERROR_POLICY:
        return "blocked"
    errors = DIAGNOSTIC.findall(log)
    # The actual theorem uses rfl. A syntax error, missing import or unrelated
    # error (even in the expected module) is not the desired counterexample.
    if not errors or "Not a definitional equality:" not in log:
        return "blocked"
    lines = source.decode().splitlines()
    for obligation, constructor, status_code in ((OBLIGATION, "invalid_input", 400),
                                                  (OTHER_OBLIGATION, "internal_error", 500)):
        first = next(i for i, line in enumerate(lines, 1) if line.startswith(f"theorem {obligation} "))
        last = next(i for i in range(first + 1, len(lines) + 1) if not lines[i - 1].strip())
        if f'({status_code}, "{constructor}")' in log and f"({constructor} " in log and all(
            path == f"{module}.lean" and first <= int(line) < last and
            message.startswith(("Not a definitional equality:", "Type mismatch"))
            for path, line, message in errors
        ):
            return {"rejected": {"obligation": obligation}}
    return "blocked"


def execute(lean, directory, sources):
    directory.mkdir()
    for name, content in sources.items():
        path = directory / f"{name}.lean"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    environment = {**os.environ, "LEAN_PATH": str(directory)}
    outcome = "passed"
    steps = []
    for module, content in sources.items():
        command = [str(lean), "-DwarningAsError=true", "-o", f"{module}.olean", f"{module}.lean"]
        result = subprocess.run(command, cwd=directory, env=environment, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        log = f"{module}.log"
        (directory / log).write_text(result.stdout)
        steps.append({"command": command, "exit_code": result.returncode, "log": log})
        if result.returncode:
            outcome = classify(module, result.returncode, result.stdout, content)
            break
    observed = {name: (directory / f"{name}.lean").read_bytes() for name in sources}
    receipt = {"steps": steps, "outcome": outcome, "source_digest": source_digest(observed)}
    (directory / "execution.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


def run(lean, report):
    atom, = by_id(STUDIO, [ATOM_ID])
    content = atom.read_bytes()
    header = content.decode().split("\n---\n", 1)[0].splitlines()
    if status(atom) != "active" or f"  Version: {REVISION}" not in header:
        raise ValueError(f"Rebind the regression to the exact Active {ATOM_ID}@{REVISION} revision")
    backend = (ROOT / f"{BACKEND}.lean").read_bytes()
    claim = lean_section(atom, "Formal Claim").encode()
    good = {BACKEND: backend, ERROR_POLICY: claim}
    defect = {**good, ERROR_POLICY: replace_once(claim, b'(400, "invalid_input")\n  |', b'(500, "invalid_input")\n  |')}
    wrong = {**good, ERROR_POLICY: replace_once(claim, b'| .internal_error => (500, "internal_error")',
                                               b'| .internal_error => (500, "invalid_input")')}
    setup = {**good, ERROR_POLICY: replace_once(claim, b'import FormalSpecBackend\n', b'import MissingPilotFoundation\n')}
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    baseline = execute(lean, report / "valid", good)
    observed_defect = execute(lean, report / "defect", defect)
    other = execute(lean, report / "wrong-obligation", wrong)
    unavailable = execute(lean, report / "broken-setup", setup)
    expected = {
        "atomRevision": f"{ATOM_ID}@{REVISION}", "atomDigest": digest(content),
        "obligation": OBLIGATION, "evidenceKind": "kernelProof", "leanVersion": version,
        "baselineDigest": source_digest(good), "defectDigest": source_digest(defect),
    }
    binding = {**expected, "atomDigest": digest(atom.read_bytes()),
               "baselineDigest": baseline["source_digest"], "defectDigest": observed_defect["source_digest"]}
    receipt = {"binding": binding, "validControl": baseline["outcome"], "defectControl": observed_defect["outcome"]}
    if other["outcome"] != {"rejected": {"obligation": OTHER_OBLIGATION}} or unavailable["outcome"] != "blocked":
        raise AssertionError("The wrong-obligation and broken-setup controls did not exercise their intended cases")
    checks, expected_verdicts = [], []

    def case(identifier, verdict, *, evidence=receipt, requirement=expected):
        checks.append({"id": identifier, "expected": requirement, "receipt": evidence})
        expected_verdicts.append({"id": identifier, "verdict": verdict})

    case("bound_regression", "verified")
    case("stale_revision", "binding_mismatch", evidence={**receipt, "binding": {**binding, "atomRevision": f"{ATOM_ID}@0"}})
    case("swapped_subject", "binding_mismatch", evidence={**receipt, "binding": {**binding, "defectDigest": baseline["source_digest"]}})
    case("wrong_evidence_kind", "binding_mismatch", evidence={**receipt, "binding": {**binding, "evidenceKind": "interpreterComparison"}})
    case("skipped_valid_control", "valid_control_not_passed", evidence={**receipt, "validControl": "skipped"})
    for identifier, execution, sources in (("wrong_obligation", other, wrong), ("setup_failure", unavailable, setup)):
        # Use these controls' own source bindings to isolate the failure reason.
        case(identifier, "defect_control_not_rejected_at_obligation",
             evidence={**receipt, "binding": {**binding, "defectDigest": execution["source_digest"]},
                       "defectControl": execution["outcome"]},
             requirement={**expected, "defectDigest": source_digest(sources)})
    request, output = report / "review-input.json", report / "verdicts.json"
    request.write_text(json.dumps(checks, indent=2) + "\n")
    environment = {**os.environ, "LEAN_PATH": str(report)}
    subprocess.run([lean, "-DwarningAsError=true", "-o", report / "BoundRegressionEvidence.olean",
                    "BoundRegressionEvidence.lean"], cwd=ROOT, env=environment, check=True)
    subprocess.run([lean, "-DwarningAsError=true", "--run", "ReviewBoundRegression.lean", request, output],
                   cwd=ROOT, env=environment, check=True)
    if json.loads(output.read_text()) != expected_verdicts:
        raise AssertionError(f"Unexpected evidence-policy verdicts; read {output}")
    print(f"PASS AN-S-5847@{REVISION} {OBLIGATION}; caught {len(checks) - 1} evidence controls: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    report = args.report.resolve()
    report.mkdir()
    run(args.lean.resolve(strict=True), report)


if __name__ == "__main__":
    main()
