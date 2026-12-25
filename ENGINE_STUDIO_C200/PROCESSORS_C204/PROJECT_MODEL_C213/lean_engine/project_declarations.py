"""Compile exact Project declarations already admitted by the C213 input port."""

import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from .model_build_receipt import require_model_build
from .project_model_package import (
    MODULE,
    ProjectModelPackage,
    finalize_project_model,
)

ENGINE = Path(__file__).resolve().parent
LAYERS = (
    "LAYER_1_LEAN_EDSL_C224",
    "LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225",
    "LAYER_3_ANECHOIC_PROJECT_MODEL_C226",
)


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class SourceRevision:
    path: str
    atom_ref: str


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class AdmittedProjectDeclaration:
    source: SourceRevision
    module_name: str
    template_id: str
    viewpoint: str
    body: str
    project_parent: SourceRevision | None = None


def _canonical_modules(package: Path):
    return [
        {
            "module_name": ".".join(
                path.relative_to(package).with_suffix("").parts
            ),
            "layer": layer,
        }
        for layer, prefix in enumerate(LAYERS, 1)
        for path in sorted((package / prefix).rglob("*.olean"))
    ]


def compile_project_declarations(
    lean: Path,
    canonical_model: Path,
    canonical_package: Path,
    declarations: tuple[AdmittedProjectDeclaration, ...],
    destination: Path,
) -> ProjectModelPackage:
    """Compile a closed Project roster; do not publish or read carrier paths."""
    lean, canonical_package = (
        lean.resolve(strict=True),
        canonical_package.resolve(strict=True),
    )
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    require_model_build(canonical_model, canonical_package, version)
    modules = {item.module_name for item in declarations}
    if (
        not declarations
        or len({module.casefold() for module in modules}) != len(declarations)
        or not all(MODULE.fullmatch(module) for module in modules)
    ):
        raise ValueError(
            "Expected distinct admissible C213 Project module names"
        )
    canonical = _canonical_modules(canonical_package)
    if {row["layer"] for row in canonical} != {1, 2, 3}:
        raise ValueError(
            "Expected all three verified Canonical declaration layers"
        )
    if {module.casefold() for module in modules}.intersection(
        row["module_name"].casefold() for row in canonical
    ):
        raise ValueError(
            "Project Model modules cannot replace Canonical modules"
        )
    with TemporaryDirectory(
        prefix="c213-declarations-", dir=destination.parent
    ) as scratch:
        root = Path(scratch).resolve()
        inputs, result, runner = (
            root / "inputs.json",
            root / "modules.json",
            root / "run_manifest.lean",
        )
        inputs.write_text(
            json.dumps(
                {
                    "canonical": canonical,
                    "declarations": [
                        {
                            **vars(row),
                            "source": vars(row.source),
                            "project_parent": vars(row.project_parent)
                            if row.project_parent
                            else None,
                        }
                        for row in declarations
                    ],
                }
            ),
            encoding="utf-8",
        )
        runner.write_text(
            "import canonical_manifest_driver\n", encoding="utf-8"
        )
        env = {
            **os.environ,
            "LEAN_PATH": os.pathsep.join((str(root), str(canonical_package))),
        }
        subprocess.run(
            [
                lean,
                "-DwarningAsError=true",
                "--run",
                ENGINE / "compile_project_declarations.lean",
                inputs,
                result,
                root,
                runner,
            ],
            cwd=root,
            env=env,
            check=True,
        )
        try:
            compiled = json.loads(result.read_bytes())
        except (OSError, ValueError) as error:
            raise ValueError(
                "Missing or invalid C213 compilation receipt"
            ) from error
        if (
            not isinstance(compiled, list)
            or len(compiled) != len(modules)
            or any(
                not isinstance(entry, str) or entry not in modules
                for entry in compiled
            )
            or set(compiled) != modules
        ):
            raise ValueError(
                "C213 compiler did not confirm the complete Project declaration roster"
            )
        return finalize_project_model(
            lean,
            canonical_model,
            canonical_package,
            root,
            tuple(compiled),
            destination,
        )
