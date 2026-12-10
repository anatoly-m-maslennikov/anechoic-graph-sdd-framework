"""Check the Lean Ontology Engine Lean package and optionally export the Model tree."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
MODULES = (
    "../../LAYER_1_LEAN_EDSL_C224/_SPEC/FORMAL_LEAN/lean_edsl.lean",
    "../../LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225/_SPEC/FORMAL_LEAN/anechoic_abstract_model.lean",
    "../../LAYER_3_ANECHOIC_PROJECT_MODEL_C226/_SPEC/FORMAL_LEAN/anechoic_project_model.lean",
    "relation_catalog",
    "model_manifests",
    "parent_relation_admission",
    "stage2_model",
    "stage2_validation",
    "stage2_manifest_admission",
    "stage2_model_overlay",
    "stage2_model_name_selection",
    "stage2_model_publication",
    "stage2_project_model_build",
    "manifest_source_checks",
    "entity_validation",
    "model_tree",
    "model_ownership_checks",
)
SUITES = (
    "entity_validation_checks.lean",
    "generated_validation_checks.lean",
    "stage2_generated_checks.lean",
    "stage2_admission_checks.lean",
    "stage2_overlay_checks.lean",
    "stage2_name_selection_checks.lean",
    "stage2_compiled_overlay_checks.lean",
    "stage2_publication_checks.lean",
)


def verify(lean: Path, output: Path | None) -> None:
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split("  ", 1)
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch: {name}")

    with tempfile.TemporaryDirectory() as directory:
        scratch = Path(directory)
        tree = scratch / "model-tree.json"
        env = os.environ.copy()
        env["LEAN_PATH"] = directory
        env["PATH"] = os.pathsep.join((str(lean.parent), env.get("PATH", "")))
        env.pop("ANECHOIC_MODEL_TREE_OUTPUT", None)
        if output is not None:
            env["ANECHOIC_MODEL_TREE_OUTPUT"] = str(tree)

        subprocess.run([lean, "--version"], check=True, cwd=ROOT, env=env)
        command = [lean, "-DwarningAsError=true", "-Dlinter.unusedVariables=true"]
        for module in MODULES:
            source = ROOT / (module if module.endswith(".lean") else f"{module}.lean")
            subprocess.run(
                [*command, "--root", source.parent, "-o", scratch / f"{source.stem}.olean", source],
                check=True, cwd=ROOT, env=env,
            )
        for suite in SUITES:
            subprocess.run([*command, suite], check=True, cwd=ROOT, env=env)
        if output is not None:
            shutil.move(tree, output)
    print("PASS Lean Ontology Engine Lean Model and all Relation Manifests")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path, help="path to the Lean executable")
    parser.add_argument("output", nargs="?", type=Path, help="optional Model tree JSON path")
    args = parser.parse_args()
    try:
        verify(args.lean.absolute(), args.output.absolute() if args.output is not None else None)
    except subprocess.CalledProcessError as error:
        return error.returncode if error.returncode > 0 else 128 - error.returncode
    except (OSError, ValueError) as error:
        print(f"Verification failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
