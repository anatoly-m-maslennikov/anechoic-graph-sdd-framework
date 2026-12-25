"""Run the bounded generated checks for the Studio core and real translators."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
STUDIO = REPO / "LAYER_4_ENGINE_STUDIO_C14"
MODEL = HERE / "PROJECT_MODEL_C213/lean_engine"
PROGRAMMATIC = STUDIO / "FEATURE_PROGRAMMATIC"
BLUEPRINT = (
    REPO
    / "_anechoic_anechoic/LAYER_1_ONTOLOGY_BLUEPRINT_C82/LAYER_1_ONTOLOGY_BLUEPRINT_C222/_SPEC/FORMAL_LEAN"
)
AUTOFORM = (
    PROGRAMMATIC
    / "ARCHITECTURE_ANALYSIS_C73/IMPLEMENTATION_VERIFICATION_C74"
    / "verification/core_generated_translation.py"
)
RUST = (
    HERE.parent
    / "DB_SERVER_C202/DB_KERNEL_C115/verification/core_generated_rust.py"
)


class Reports:
    def __init__(self, directory, timeout):
        self.directory = directory
        self.timeout = timeout
        self.rows = []

    def run(self, name, command, *, env, cwd=HERE, evidence=None):
        logfile = self.directory / f"{name}.log"
        print(f"RUN {name}", flush=True)
        try:
            with logfile.open("x", encoding="utf-8") as log:
                completed = subprocess.run(
                    command,
                    cwd=cwd,
                    env=env,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    timeout=self.timeout,
                )
            passed = completed.returncode == 0 and (
                evidence is None or evidence.is_file()
            )
            detail = {"exit_code": completed.returncode}
            if completed.returncode == 0 and not passed:
                detail["reason"] = "command produced no evidence file"
        except (OSError, subprocess.TimeoutExpired) as error:
            passed = False
            detail = {"reason": str(error)}
        self.rows.append(
            {
                "suite": name,
                "status": "passed" if passed else "failed",
                "log": logfile.name,
                **(
                    {"evidence": evidence.name}
                    if evidence and evidence.is_file()
                    else {}
                ),
                **detail,
            }
        )
        print(f"{'PASS' if passed else 'FAIL'} {name}: {logfile}", flush=True)
        return passed

    def skip(self, name, reason, *, requested=True):
        status = "blocked" if requested else "not_requested"
        self.rows.append({"suite": name, "status": status, "reason": reason})
        print(f"{status.upper()} {name}: {reason}", flush=True)


def verify(args, reports, scratch):
    lean = args.lean.resolve(strict=True)
    env = {
        **os.environ,
        "PATH": os.pathsep.join(
            (str(lean.parent), os.environ.get("PATH", ""))
        ),
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    for key in ("PYTHONOPTIMIZE", "LEAN_PATH", "ANECHOIC_MODEL_TREE_OUTPUT"):
        env.pop(key, None)
    if args.model:
        model, package = args.model.resolve(), args.package.resolve()
        origin = "supplied Model export and verified C213 package"
        model_ready = True
    else:
        model, package = (
            reports.directory / "generated-model.json",
            scratch / "c213-package",
        )
        origin = "fresh C213 verification and Model export from the candidate Blueprint"
        model_ready = reports.run(
            "model_export",
            [
                sys.executable,
                "-B",
                MODEL / "verify.py",
                lean,
                model,
                "--blueprint",
                args.blueprint.resolve(strict=True),
                "--package-dir",
                package,
            ],
            env=env,
            cwd=REPO,
            evidence=model,
        )
    basis = {"origin": origin}
    if model_ready:
        pairing = reports.directory / "model-build-pair.json"
        model_ready = reports.run(
            "model_build_pair",
            [
                sys.executable,
                "-B",
                HERE / "core_model_pair_checks.py",
                model,
                package,
                pairing,
                "--lean",
                lean,
            ],
            env=env,
            evidence=pairing,
        )
        if model_ready:
            basis.update(
                json.loads(pairing.read_text(encoding="utf-8"))["basis"]
            )
    if model_ready:
        model_env = {**env, "LEAN_PATH": str(package)}
        model_report = reports.directory / "model-generated.json"
        reports.run(
            "model_declarations_instances",
            [
                lean,
                "-DwarningAsError=true",
                "--run",
                MODEL / "CoreModelGeneratedChecks.lean",
                model_report,
            ],
            env=model_env,
            cwd=MODEL,
            evidence=model_report,
        )
        boundary_report = reports.directory / "structure-spec-realization.json"
        reports.run(
            "structure_spec_realization",
            [
                sys.executable,
                "-B",
                HERE / "core_boundary_cases.py",
                model,
                boundary_report,
                "--lean",
                lean,
            ],
            env=env,
            evidence=boundary_report,
        )
    else:
        for name in (
            "model_declarations_instances",
            "structure_spec_realization",
        ):
            reports.skip(
                name,
                "a verified C213 package and its Model export are required",
            )

    if args.engines_only:
        reports.skip(
            "python_javascript_translation", "--engines-only", requested=False
        )
        reports.skip("rust_translation", "--engines-only", requested=False)
    else:
        translation = reports.directory / "python-javascript-translation.json"
        interpreter = (
            args.autoform_lean.resolve(strict=True)
            if args.autoform_lean
            else lean
        )
        command = [
            sys.executable,
            "-B",
            AUTOFORM,
            translation,
            "--lean",
            interpreter,
        ]
        if args.require_autoform_pin:
            command.append("--require-lean-pin")
        reports.run(
            "python_javascript_translation",
            command,
            env=env,
            evidence=translation,
        )
        if model_ready:
            rust = reports.directory / "rust-translation.json"
            reports.run(
                "rust_translation",
                [
                    sys.executable,
                    "-B",
                    RUST,
                    rust,
                    "--lean",
                    lean,
                    "--package",
                    package,
                ],
                env=env,
                evidence=rust,
            )
        else:
            reports.skip(
                "rust_translation",
                "the current DB arity proof requires the verified C213 package",
            )
    return basis


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "report_dir",
        type=Path,
        help="new directory for JSON evidence and logs",
    )
    parser.add_argument("--lean", type=Path, required=True)
    parser.add_argument(
        "--autoform-lean",
        type=Path,
        help="separate Lean for the compiled Autoform Core",
    )
    parser.add_argument(
        "--require-autoform-pin",
        action="store_true",
        help="reject an override of Autoform's Lean pin",
    )
    parser.add_argument("--blueprint", type=Path, default=BLUEPRINT)
    parser.add_argument(
        "--model", type=Path, help="reuse an already verified Model export"
    )
    parser.add_argument(
        "--package", type=Path, help="verified C213 package for that export"
    )
    parser.add_argument(
        "--engines-only",
        action="store_true",
        help="explicitly leave translation out of this run",
    )
    parser.add_argument(
        "--timeout", type=int, default=900, help="seconds per suite"
    )
    args = parser.parse_args()
    if (args.model is None) != (args.package is None) or args.timeout < 1:
        parser.error(
            "supply both --model and --package, or neither; timeout must be positive"
        )
    if args.engines_only and args.require_autoform_pin:
        parser.error("--require-autoform-pin requires the translator suites")
    reports = Reports(args.report_dir.resolve(), args.timeout)
    reports.directory.mkdir()
    with tempfile.TemporaryDirectory(prefix="studio-core-checks-") as tmp:
        basis = verify(args, reports, Path(tmp).resolve())
    requested_passed = all(
        row["status"] in ("passed", "not_requested") for row in reports.rows
    )
    summary = {
        "schema": "studio-core-generated-checks/v1",
        "model_basis": basis,
        "suites": reports.rows,
        "requested_passed": requested_passed,
        "full_core_passed": requested_passed and not args.engines_only,
    }
    (reports.directory / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    return 0 if requested_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
