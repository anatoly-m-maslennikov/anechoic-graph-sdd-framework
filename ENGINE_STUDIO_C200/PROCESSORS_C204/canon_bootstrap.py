"""Build Model/Templates, Structure and Formal Spec from one local workspace."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from ARCHITECTURE_C215.local_lean_compiler import LocalLeanCompiler
from pydantic import ConfigDict
from pydantic.dataclasses import dataclass
from verify_local import compile_local_canon

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MODEL_BUILD = HERE / "PROJECT_MODEL_C213/lean_engine/verify.py"
POLICY = (
    REPO
    / "_anechoic_anechoic/ENGINE_STUDIO_C200/_SPEC/FORMAL_LEAN/policy-library"
)


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class Workspace:
    root: Path
    blueprint: Path
    snapshot: Path
    output: Path

    def resolve(self):
        root = self.root.resolve(strict=True)
        blueprint = (root / self.blueprint).resolve(strict=True)
        snapshot = (root / self.snapshot).resolve(strict=True)
        target = root / self.output
        output = target.parent.resolve(strict=True) / target.name
        if (
            not root.is_dir()
            or not all(
                path.is_relative_to(root)
                for path in (blueprint, snapshot, output)
            )
            or not blueprint.is_dir()
            or not snapshot.is_file()
            or output.exists()
            or output.is_symlink()
        ):
            raise ValueError(
                "Select existing workspace inputs and a new output directory in the same workspace"
            )
        return Workspace(root, blueprint, snapshot, output)


def build_model(blueprint, work, lean):
    model = work / "model.json"
    package = work / "model-package"
    env = {
        **os.environ,
        "PATH": os.pathsep.join(
            (str(lean.parent), os.environ.get("PATH", ""))
        ),
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    for key in ("LEAN_PATH", "PYTHONOPTIMIZE", "ANECHOIC_MODEL_TREE_OUTPUT"):
        env.pop(key, None)
    subprocess.run(
        [
            sys.executable,
            "-B",
            MODEL_BUILD,
            lean,
            model,
            "--blueprint",
            blueprint,
            "--package-dir",
            package,
        ],
        cwd=REPO,
        env=env,
        check=True,
    )
    return model, package


def publish_local(output, model, package, artifacts):
    output.mkdir()
    shutil.copyfile(model, output / "model.json")
    shutil.copytree(package, output / "model-package")
    for name, value in artifacts.items():
        with (output / name).open("x", encoding="utf-8") as stream:
            json.dump(
                value, stream, ensure_ascii=False, sort_keys=True, indent=2
            )
            stream.write("\n")


def bootstrap(workspace, lean):
    selected = workspace.resolve()
    lean = lean.resolve(strict=True)
    snapshot = json.loads(selected.snapshot.read_text(encoding="utf-8"))
    with TemporaryDirectory(prefix="canon-files-") as scratch:
        work = Path(scratch)
        model, package = build_model(selected.blueprint, work, lean)
        compiler = LocalLeanCompiler(lean, work / "architecture", POLICY)
        structure, specs, warnings, _ = compile_local_canon(
            model.read_text(encoding="utf-8"), snapshot, compiler
        )
        publish_local(
            selected.output,
            model,
            package,
            {
                "structure.json": structure,
                "formal-spec.json": specs,
                "diagnostics.json": {
                    "structure": warnings[0],
                    "formal_spec": warnings[1],
                },
            },
        )
    return selected.output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("workspace", "blueprint", "snapshot", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--lean", required=True, type=Path)
    args = parser.parse_args()
    bootstrap(
        Workspace(args.workspace, args.blueprint, args.snapshot, args.output),
        args.lean,
    )


if __name__ == "__main__":
    main()
