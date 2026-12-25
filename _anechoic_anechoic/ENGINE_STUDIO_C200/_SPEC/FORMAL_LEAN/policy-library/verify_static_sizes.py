"""Pilot a Studio static-policy evaluator using C96's existing size measurements."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys

import yaml

from studio_atoms import STUDIO
from verify import ROOT

REPO = STUDIO.parents[1]
CURRENT = STUDIO.parent / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15"
ATOM_PINS = {
    "moduleSize": ("AN-S-5050", 4, "ProgrammaticModuleBounds"),
    "unitSize": ("AN-S-5051", 6, "ProgrammaticUnitBounds"),
}


def digest(content):
    return sha256(content).hexdigest()


def load_selected_claim(rule):
    atom_id, revision, module = ATOM_PINS[rule]
    atom, = CURRENT.glob(f"{atom_id}-*-POLICY--*.md")
    content = atom.read_bytes()
    _, header, body = content.decode().split("---\n", 2)
    metadata = yaml.safe_load(header)
    state = metadata["state"]
    if (metadata["atom_id"] != atom_id or metadata["container"]["component"] != "C15"
            or state["status"] != "active" or state["version"] != revision):
        raise ValueError(f"Expected scoped source Policy pin {atom_id}@{revision}")
    _, claim = body.split("\n### Formal Claim\n")
    _, claim = claim.split("```lean\n", 1)
    claim, _ = claim.split("\n```", 1)
    return module, claim + "\n", {"atomRevision": f"{atom_id}@{revision}", "atomDigest": digest(content)}


def compile_review(lean, report, environment):
    policies = {}
    for rule in ATOM_PINS:
        module, source, pin = load_selected_claim(rule)
        src = report / f"{module}.lean"
        src.write_text(source)
        subprocess.run([lean, "-DwarningAsError=true", "-o", src.with_suffix(".olean"), src],
                       cwd=report, env=environment, check=True)
        policies[rule] = pin
    subprocess.run([lean, "-DwarningAsError=true", "-o", report / "StaticSizeEvidence.olean",
                    ROOT / "StaticSizeEvidence.lean"], cwd=ROOT, env=environment, check=True)
    return policies


def fixtures():
    for extension in ("py", "js", "ts", "svelte"):
        for count in (150, 151):
            source = ("x = 0\n" if extension == "py" else "x = 0;\n") * count
            if extension == "svelte":
                source = f"<script>\n{source}</script>\n<p>Not a script statement.</p>\n"
            yield f"module_{count}.{extension}", "moduleSize", source, count, count == 150
    for count in (25, 26):
        yield f"statements_{count}.py", "unitSize", "def f():\n" + "    x = 0\n" * count, (count, 0, 0), count == 25
    for depth in (4, 5):
        body = "".join("    " * i + "if True:\n" for i in range(1, depth + 1))
        source = f"def f():\n{body}" + "    " * (depth + 1) + "pass\n"
        yield f"nesting_{depth}.py", "unitSize", source, (depth + 1, depth, 0), depth == 4
    for extension in ("py", "js", "ts", "svelte"):
        for count in (5, 6):
            args = ", ".join(f"a{i}" for i in range(count))
            source = f"def f({args}):\n    pass\n" if extension == "py" else f"function f({args}) {{ return 0; }}\n"
            if extension == "svelte":
                source = f"<script>\n{source}</script>\n<p>Not a script statement.</p>\n"
            yield f"parameters_{count}.{extension}", "unitSize", source, (1, 0, count), count == 5


def parse_size(checker, name, source):
    if name.endswith(".py"):
        return checker.python_size(name, source)
    size, = checker.web_sizes(REPO, [{"path": name, "source": source}])
    return size


def checker_identity(checker):
    frontend = REPO / checker.sources.FRONTEND
    lock = frontend / "package-lock.json"
    package_pins = read_json_artifact(lock)["packages"]
    for name in ("typescript", "svelte"):
        installed = read_json_artifact(frontend / "node_modules" / name / "package.json")["version"]
        if installed != package_pins[f"node_modules/{name}"]["version"]:
            raise ValueError(f"Installed parser {name} {installed} differs from the frontend lockfile")
    files = [Path(checker.__file__), Path(checker.sources.__file__), frontend / "scripts/source-function-sizes.ts", lock]
    identity = {"files": {str(path.relative_to(REPO)): digest(path.read_bytes()) for path in files},
                "python": sys.version, "node": subprocess.check_output(["node", "--version"], text=True).strip()}
    return digest(json.dumps(identity, sort_keys=True).encode()), identity


def request(report, checker, checker_digest, pins):
    cases = []
    for name, rule, source, expected_metrics, _ in fixtures():
        path = report / name
        path.write_text(source)
        expected = {**pins[rule], "rule": rule, "checkerDigest": checker_digest,
                    "scope": f"generated-size-pilot/{name}", "sourceDigest": digest(source.encode())}
        observed_source = path.read_bytes()
        module, units = parse_size(checker, name, observed_source.decode())
        measured = module
        metrics = {"moduleStatementCount": {"statements": module}}
        if rule == "unitSize":
            (_, _, statements, nesting, parameters), = units
            measured = (statements, nesting, parameters)
            metrics = {"unitMetrics": {"metrics": {"statements": statements, "nesting": nesting, "parameters": parameters}}}
        if measured != expected_metrics:
            raise AssertionError(f"{name}: expected measured {expected_metrics}, got {measured}")
        cases.append({"id": name, "expected": expected, "observed": {**expected, "sourceDigest": digest(observed_source)},
                      "measurement": metrics})
    return cases


def review(lean, report, environment, cases):
    valid = cases[0]
    for name, field, value in (("stale_rule_pin", "atomRevision", "AN-S-5050@3"),
                               ("wrong_scope", "scope", "another-project"),
                               ("wrong_checker", "checkerDigest", "different-checker"),
                               ("swapped_source", "sourceDigest", "different-source")):
        cases.append({**valid, "id": name, "observed": {**valid["observed"], field: value}})
    cases.append({**valid, "id": "missing_measurement", "measurement": None})
    unit = next(case for case in cases if case["expected"]["rule"] == "unitSize")
    cases.append({**valid, "id": "wrong_measurement_kind", "measurement": unit["measurement"]})
    inputs, output = report / "size-evidence.json", report / "size-verdicts.json"
    inputs.write_text(json.dumps(cases, indent=2) + "\n")
    subprocess.run([lean, "-DwarningAsError=true", "--run", "ReviewStaticSize.lean", inputs, output],
                   cwd=ROOT, env=environment, check=True)
    return read_json_artifact(output)


def read_json_artifact(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ValueError(f"Cannot read required JSON artifact {path}: {error}") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    lean, report = args.lean.resolve(strict=True), args.report.resolve()
    report.mkdir()
    sys.path.insert(0, str(REPO))
    from LAYER_5_QUALITY_ASSURANCE_C223.LAYER_1_TEST_GATES_C96.source_inventory import (
        source_sizes,
    )

    environment = {**os.environ, "LEAN_PATH": str(report)}
    pins = compile_review(lean, report, environment)
    checker_digest, identity = checker_identity(source_sizes)
    (report / "checker-identity.json").write_text(json.dumps(identity, indent=2) + "\n")
    cases = request(report, source_sizes, checker_digest, pins)
    expected = {name: "satisfied" if conforms else "violation" for name, _, _, _, conforms in fixtures()}
    verdicts = review(lean, report, environment, cases)
    if {row["id"]: row["verdict"] for row in verdicts} != {case["id"]: expected.get(case["id"], "unverified") for case in cases}:
        raise AssertionError(f"Unexpected or missing Static Policy verdicts: {report / 'size-verdicts.json'}")
    print(f"PASS {len(expected)} measured boundaries and {len(cases) - len(expected)} evidence controls: {report}")


if __name__ == "__main__":
    main()
