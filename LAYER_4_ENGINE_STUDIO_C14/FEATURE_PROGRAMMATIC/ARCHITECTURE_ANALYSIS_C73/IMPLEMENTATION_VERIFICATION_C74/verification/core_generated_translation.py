"""Bounded, live C74 Autoform/Joern translation and Lean-interpreter differential check.

Invocation with the locked Engine interpreter (from any directory):
  JOERN_HOME=/path/to/joern-cli AUTOFORM_CHECKOUT=/path/to/autoform \
  AUTOFORM_CORE=/path/to/compiled-autoform-checkout \
  "$ENGINE_PYTHON" -B core_generated_translation.py OUTPUT_JSON --lean /path/to/lean

AUTOFORM_CORE defaults to AUTOFORM_CHECKOUT. The core must already have compiled
Autoform/Lang/Core oleans for the *same* Lean executable. No installed/stubbed
translator is substituted for the C74 code_to_lean.py CLI. Exit 0 only if both
languages compare and both negative controls are rejected. Evidence is concrete
Lean interpreter evaluation, not a kernel theorem or whole-language guarantee.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile

ENGINE = Path(__file__).resolve().parents[4]  # LAYER_4_ENGINE_STUDIO_C14
MODULE = "FEATURE_PROGRAMMATIC.ARCHITECTURE_ANALYSIS_C73.IMPLEMENTATION_VERIFICATION_C74.code_to_lean"
CASES = (-1024, *range(-4, 5), 1024)
AUTOFORM_PIN = "2aea8bee73d176b659c1f77e70e8de6799abec76"
SOURCES = {
    "python": ("sample.py", "def adjust(x):\n    return x * 2 + 3\n", "PYTHONSRC"),
    "javascript": ("sample.js", "function adjust(x) { return x * 2 + 3; }\n", "JSSRC"),
}


def run(argv, *, cwd, env, timeout=180):
    try:
        p = subprocess.run([str(x) for x in argv], cwd=cwd, env=env,
                           capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError(f"{argv[0]}: {exc}") from exc
    if p.returncode:
        raise RuntimeError(f"{argv[0]} exit {p.returncode}: {(p.stderr + p.stdout)[-2500:]}")
    return p.stdout


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def holes(node):
    found = []
    stack = [node]
    while stack:
        item = stack.pop()
        if isinstance(item, dict):
            if item.get("k") in ("hole", "holeS"):
                found.append(item.get("label", "unnamed"))
            stack.extend(item.values())
        elif isinstance(item, list):
            stack.extend(item)
    return found


def native(language, source, work):
    if language == "python":
        code = ("import importlib.util,json,sys; s=importlib.util.spec_from_file_location('sample',sys.argv[1]); "
                "m=importlib.util.module_from_spec(s); s.loader.exec_module(m); "
                "print(json.dumps([m.adjust(x) for x in json.loads(sys.argv[2])]))")
        command = [sys.executable, "-B", "-c", code, source, json.dumps(CASES)]
    else:
        # The source remains exactly the Joern input; require() needs an export,
        # so evaluate that file as a script in a fresh VM context instead.
        code = ("const fs=require('fs'),vm=require('vm'); "
                "const ctx=vm.createContext({}); vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),ctx); "
                "console.log(JSON.stringify(JSON.parse(process.argv[2]).map(x=>ctx.adjust(x))))")
        command = ["node", "-e", code, source, json.dumps(CASES)]
    return json.loads(run(command, cwd=work, env=os.environ.copy()))


def binary64(value):
    # The generated range is exactly representable. Keep JS's Number result
    # typed as binary64; an integer result is not an acceptable substitute.
    return struct.unpack(">Q", struct.pack(">d", value))[0]


def check_language(language, source_name, text, frontend, work, env, lean, core):
    source = work / source_name
    source.write_text(text)
    (work / "source" / source_name).write_text(text)
    generated = work / "Implementation.lean"
    command = [sys.executable, "-B", "-m", MODULE, str(source), "--output", str(generated),
               "--sha256", sha(source)]
    run(command, cwd=work, env=env, timeout=240)
    if not generated.is_file() or not generated.stat().st_size:
        raise RuntimeError("C74 CLI did not produce a nonempty Lean model")
    # The AST is deliberately exported again using the same pinned real tools.
    # This checks for holes, which are not detectable from a successful typecheck.
    cpg, ast_file = work / "inspect.cpg", work / "inspect.json"
    joern = Path(env["JOERN_HOME"])
    run([joern / "joern-parse", work / "source", "--language", frontend,
         "--output", cpg], cwd=work, env=env, timeout=240)
    run([joern / "joern", "--script", Path(env["AUTOFORM_CHECKOUT"]) / "cartographer/export_ast.sc",
         "--param", f"cpgPath={cpg}", "--param", f"out={ast_file}",
         "--param", "dataModel=lp64"], cwd=work, env=env, timeout=240)
    ast = json.loads(ast_file.read_text())
    suffix = "<module>.adjust" if language == "python" else "::program:adjust"
    funcs = [f for f in ast if isinstance(f, dict) and f.get("name", "").endswith(suffix)]
    if len(funcs) != 1:
        raise RuntimeError(f"expected one exported adjust function, got {len(funcs)}")
    missing = holes(funcs[0])
    if missing:
        raise RuntimeError(f"adjust has untranslated constructs: {missing}")
    entry = funcs[0]["name"]
    expected = [x * 2 + 3 for x in CASES]  # independent specification, not from generated AST
    observed_native = native(language, source, work)
    if observed_native != expected:
        raise RuntimeError(f"native runtime differs from independent specification: {observed_native} != {expected}")
    built = work / "Autoform/Generated/Implementation.olean"
    built.parent.mkdir(parents=True)
    (work / "Autoform/Lang").symlink_to(core / ".lake/build/lib/lean/Autoform/Lang", target_is_directory=True)
    model = built.with_suffix(".lean")
    model.write_bytes(generated.read_bytes())
    deps = sorted((core / ".lake/packages").glob("*/.lake/build/lib/lean"))
    lean_env = env | {"LEAN_PATH": os.pathsep.join(map(str, [work, core / ".lake/build/lib/lean", *deps]))}
    run([lean, "-o", built, model], cwd=work, env=lean_env, timeout=180)
    scratch = work / "Compare.lean"
    expressions = []
    for x in CASES:
        arg = f"Val.int ({x})" if language == "python" else f"Val.float (Fl.ofBits {binary64(x)})"
        expressions.append(
            f'  Autoform.Core.runFunc Autoform.Generated.Implementation.program 500 '
            f'{json.dumps(entry)} [{arg}]')
    scratch.write_text(
        "import Autoform.Generated.Implementation\n"
        "open Autoform.Core\n"
        "def observe (r : EResult) : String := match r with\n"
        '  | .val (.int n) => "int:" ++ toString n\n'
        '  | .val (.float f) => if f.fmt = Format.binary64 then "binary64:" ++ toString f.bits else "foreign-float"\n'
        '  | .val v => "other:" ++ toString (repr v)\n'
        '  | .hole h => "hole:" ++ h\n'
        '  | .outOfFuel => "outOfFuel"\n'
        '  | .exn v => "exception:" ++ toString (repr v)\n'
        "#eval (" + "[\n" + ",\n".join(expressions) + "\n] : List EResult).map observe\n")
    output = run([lean, scratch], cwd=work, env=lean_env, timeout=180)
    match = re.search(r'\[([^\]]*)\]', output)
    if not match:
        raise RuntimeError(f"Lean emitted no interpretable evaluation: {output[-1500:]}")
    values = json.loads("[" + match.group(1) + "]")
    def lean_values_for(oracle):
        return [f"int:{v}" if language == "python" else f"binary64:{binary64(v)}" for v in oracle]

    wanted = lean_values_for(expected)
    if values != wanted:
        raise RuntimeError(f"Lean interpreter mismatch/refusal: {values} != {wanted}")
    # Run the same verdict predicate on deliberately wrong evidence, not merely
    # assert that two hand-written arrays differ.
    def verdict(native_values, lean_values, oracle):
        return native_values == oracle and lean_values == lean_values_for(oracle)

    wrong_expected = expected.copy()
    wrong_expected[0] += 1
    mutant = work / ("mutant.py" if language == "python" else "mutant.js")
    mutant.write_text(text.replace("+ 3", "+ 4"))
    changed_native = native(language, mutant, work)
    if mutant.read_text() == text or changed_native == observed_native:
        raise RuntimeError("semantic mutation did not change the runtime output")
    if verdict(observed_native, values, wrong_expected) or verdict(changed_native, values, expected):
        raise RuntimeError("negative control was accepted")
    return {"status": "passed", "evidence_kind": "Lean Core interpreter differential (not kernel proof)",
            "inputs": CASES, "oracle": expected, "native": observed_native, "lean": values,
            "negative_controls": ["wrong expected verdict rejected", "changed semantics rejected"],
            "source_sha256": sha(source), "generated_sha256": sha(generated),
            "ast_sha256": sha(ast_file), "entry": entry, "holes": missing,
            "c74_command": [str(x) for x in command]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_json", type=Path)
    parser.add_argument("--lean", required=True, type=Path)
    parser.add_argument("--require-lean-pin", action="store_true", help="reject an override of Autoform's Lean pin")
    args = parser.parse_args()
    report = {"status": "failed", "languages": {}, "evidence_kind": "Lean interpreter; not kernel proof"}
    try:
        checkout = Path(os.environ["AUTOFORM_CHECKOUT"]).resolve(strict=True)
        joern = Path(os.environ["JOERN_HOME"]).resolve(strict=True)
        core = Path(os.environ.get("AUTOFORM_CORE", checkout)).resolve(strict=True)
        lean = args.lean.resolve(strict=True)
        commit = run(["git", "rev-parse", "HEAD"], cwd=checkout, env=os.environ.copy()).strip()
        if commit != AUTOFORM_PIN:
            raise RuntimeError("C74 translator test requires the pinned Autoform checkout")
        run(["git", "diff", "--quiet", "HEAD"], cwd=checkout, env=os.environ.copy())
        pin = (checkout / "joern-version").read_text().strip()
        jars = list((joern / "lib").glob("io.joern.joern-cli-*.jar"))
        if len(jars) != 1 or jars[0].name != f"io.joern.joern-cli-{pin}.jar":
            raise RuntimeError(f"Joern installation does not match checkout pin {pin}")
        if not (core / ".lake/build/lib/lean/Autoform/Lang/Core/Semantics.olean").is_file():
            raise RuntimeError("compiled Autoform Core Semantics.olean unavailable")
        version = run([lean, "--version"], cwd=checkout, env=os.environ.copy()).strip()
        lean_pin = (checkout / "lean-toolchain").read_text().strip()
        expected_lean = lean_pin.rsplit(":v", 1)[-1]
        pin_match = f"version {expected_lean}," in version
        report["toolchain"] = {"autoform_checkout": str(checkout), "autoform_commit": commit, "joern_home": str(joern),
                               "joern_pin": pin, "joern_jar_sha256": sha(jars[0]),
                               "c74_cli_sha256": sha(ENGINE / "FEATURE_PROGRAMMATIC/ARCHITECTURE_ANALYSIS_C73/IMPLEMENTATION_VERIFICATION_C74/code_to_lean.py"),
                               "exporter_sha256": sha(checkout / "cartographer/export_ast.sc"),
                               "lean": str(lean), "lean_version": version,
                               "autoform_lean_pin": lean_pin, "lean_pin_match": pin_match,
                               "core": str(core)}
        if not pin_match and args.require_lean_pin:
            raise RuntimeError(f"Required Autoform Lean pin {lean_pin}; found {version}")
        if not pin_match:
            report["toolchain"]["qualification"] = ("Explicit Lean compiler override; compatible compiled Core "
                "required. Interpreter evidence is experimental, not evidence under Autoform's Lean pin.")
        env = os.environ.copy() | {"PYTHONPATH": str(ENGINE) + os.pathsep + os.environ.get("PYTHONPATH", ""),
                                   "AUTOFORM_CHECKOUT": str(checkout), "JOERN_HOME": str(joern),
                                   "AUTOFORM_PYTHON": sys.executable,
                                   "JAVA_TOOL_OPTIONS": (os.environ.get("JAVA_TOOL_OPTIONS", "") + " -Dfile.encoding=UTF-8").strip()}
        for language, (name, text, frontend) in SOURCES.items():
            try:
                with tempfile.TemporaryDirectory(prefix="c74-generated-" + language + "-") as temp:
                    work = Path(temp)
                    (work / "source").mkdir()
                    report["languages"][language] = check_language(
                        language, name, text, frontend, work, env, lean, core)
            except Exception as exc:
                reason = str(exc)
                if "CPG generator does not exist at:" in reason:
                    reason = "pinned Joern frontend unavailable: " + reason.split("CPG generator does not exist at:", 1)[1].splitlines()[0].strip()
                report["languages"][language] = {"status": "failed", "reason": reason}
        if all(report["languages"].get(lang, {}).get("status") == "passed" for lang in SOURCES):
            report["status"] = "passed"
    except Exception as exc:
        report["reason"] = str(exc)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "languages": {k: v["status"] for k, v in report["languages"].items()},
                      "reason": report.get("reason")}), file=sys.stderr)
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
