"""Export the checked Anechoic Model and Project Structure from the source checkout."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from .compile_project__pub import compile_static_structure


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean", type=Path, help="path to the Lean executable")
    parser.add_argument("--json-output", type=Path, help="also write the complete tree as JSON")
    parser.add_argument("--constraints-output", type=Path, help="write a second Markdown tree with value constraints")
    parser.add_argument("--reports-dir", type=Path, help="write Model tree, Property, and Manifest reports")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[3]
    compiled = compile_static_structure(str(project_root))
    model = Path(compiled["control_root"]) / "LAYER_1_ONTOLOGY_BLUEPRINT_C82/LAYER_1_ONTOLOGY_BLUEPRINT_BETA_C222/_SPEC/FORMAL_LEAN"

    with TemporaryDirectory(prefix="anechoic-model-tree-") as directory:
        output = Path(directory)
        structure = output / "structure.json"
        structure.write_text(json.dumps(compiled["structure"]), encoding="utf-8")
        tree = output / "model-tree.json"
        subprocess.run(
            [sys.executable, "-B", model / "verify.py", args.lean.resolve(), tree],
            stdout=sys.stderr,
            check=True,
        )
        command = [sys.executable, "-B", model / "render_model_tree.py", tree, "--structure", structure]
        if args.json_output is not None:
            command.extend(["--json-output", args.json_output])
        if args.constraints_output is not None:
            command.extend(["--constraints-output", args.constraints_output])
        if args.reports_dir is not None:
            command.extend(["--reports-dir", args.reports_dir])
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
