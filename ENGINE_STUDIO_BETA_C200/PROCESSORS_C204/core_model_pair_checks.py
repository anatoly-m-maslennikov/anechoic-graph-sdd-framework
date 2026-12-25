"""Exercise the Model/package pairing gate with deliberately mixed artifacts."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from PROJECT_MODEL_C213.lean_engine.model_build_receipt import (
    RECEIPT,
    require_model_build,
)


def link_or_copy(source, destination):
    try:
        os.link(source, destination)
    except OSError:
        shutil.copy2(source, destination)


def reject(name, model, package, version, expected):
    try:
        require_model_build(model, package, version)
    except ValueError as error:
        if str(error) != expected:
            raise AssertionError(
                f"{name}: wrong diagnostic: {error}"
            ) from error
    else:
        raise AssertionError(f"{name}: artifact pair unexpectedly admitted")
    return {"control": name, "diagnostic": expected, "result": "rejected"}


def check(model, package, version, scratch):
    basis = require_model_build(model, package, version)
    wrong_model = scratch / "different-model.json"
    wrong_model.write_bytes(model.read_bytes() + b"\n")
    controls = [
        reject(
            "different_model_export",
            wrong_model,
            package,
            version,
            "Model JSON does not match the C213 build receipt",
        )
    ]
    alternate = scratch / "different-package"
    shutil.copytree(package, alternate, copy_function=link_or_copy)
    changed = alternate / "C213.olean"
    replacement = scratch / "replacement.olean"
    replacement.write_bytes(changed.read_bytes() + b"\0")
    replacement.replace(changed)
    controls.append(
        reject(
            "changed_c213_package",
            model,
            alternate,
            version,
            "Compiled C213 package does not match its build receipt",
        )
    )
    (alternate / RECEIPT).unlink()
    controls.append(
        reject(
            "missing_build_receipt",
            model,
            alternate,
            version,
            "Missing C213 build receipt; export --package-dir and Model JSON in one verify.py run",
        )
    )
    return {"basis": basis, "controls": controls}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--lean", type=Path, required=True)
    args = parser.parse_args()
    version = subprocess.run(
        [args.lean, "--version"], check=True, text=True, stdout=subprocess.PIPE
    ).stdout.strip()
    with TemporaryDirectory(prefix="c213-pair-controls-") as directory:
        evidence = check(args.model, args.package, version, Path(directory))
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(evidence, output, sort_keys=True, indent=2)
        output.write("\n")
    print(
        f"PASS {len(evidence['controls'])} Model/package pairing violations rejected"
    )


if __name__ == "__main__":
    main()
