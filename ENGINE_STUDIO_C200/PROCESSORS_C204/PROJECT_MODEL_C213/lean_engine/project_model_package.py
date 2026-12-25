"""Finalize a C213 build from its already-admitted Project modules."""

import os
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from .model_build_receipt import (
    RECEIPT,
    record_model_build,
    require_model_build,
)

ENTRY = "effective_project_model"
MODULE = re.compile(r"[A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)*")


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ProjectModelPackage:
    model: Path
    package: Path
    basis: str


def _install_project_modules(
    package: Path, compiled: Path, modules: tuple[str, ...]
) -> None:
    if not modules or len({module.casefold() for module in modules}) != len(
        modules
    ):
        raise ValueError("Expected distinct admitted Project Model modules")
    for module in modules:
        if not MODULE.fullmatch(module) or module.casefold() == ENTRY:
            raise ValueError(f"Invalid Project Model module: {module}")
        relative = Path(*module.split(".")).with_suffix(".olean")
        source, target = compiled / relative, package / relative
        if source.resolve(strict=True) != source or not source.is_file():
            raise ValueError(
                f"Expected a compiled module in the C213 workspace: {module}"
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        with source.open("rb") as stream, target.open("xb") as destination:
            shutil.copyfileobj(stream, destination)


def finalize_project_model(
    lean: Path,
    canonical_model: Path,
    canonical_package: Path,
    compiled_project_modules: Path,
    modules: tuple[str, ...],
    destination: Path,
) -> ProjectModelPackage:
    """Bind the effective JSON and entry module before exposing either artifact.

    The caller is C213's compiler, not the Project or a tool client. Only pass
    modules accepted by the compiler's Project Declaration admission phase.
    This function does not discover, elaborate, or retry authored declarations.
    """
    lean = lean.resolve(strict=True)
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    require_model_build(canonical_model, canonical_package, version)
    if (canonical_package / f"{ENTRY}.olean").exists():
        raise ValueError(
            "Expected the Canonical package, not an effective Project Model"
        )
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    with TemporaryDirectory(
        prefix="c213-project-package-", dir=destination.parent
    ) as scratch:
        root = Path(scratch).resolve()
        build = root / "build"
        build.mkdir()
        package, model = build / "package", build / "model.json"
        shutil.copytree(canonical_package, package, symlinks=True)
        require_model_build(canonical_model, package, version)
        (package / RECEIPT).unlink()
        _install_project_modules(
            package, compiled_project_modules.resolve(strict=True), modules
        )
        imports = "".join(f"import {module}\n" for module in modules)
        quoted = ", ".join(f"`{module}" for module in modules)
        entry = root / f"{ENTRY}.lean"
        entry.write_text(
            f"import project_model_export\n{imports}\n"
            f"run_cmd Anechoic.Model.export_compiled_project_model [{quoted}]\n",
            encoding="utf-8",
        )
        environment = {
            **os.environ,
            "LEAN_PATH": str(package),
            "ANECHOIC_MODEL_TREE_OUTPUT": str(model),
        }
        subprocess.run(
            [
                lean,
                "-DwarningAsError=true",
                "-o",
                package / f"{ENTRY}.olean",
                entry.name,
            ],
            cwd=root,
            env=environment,
            check=True,
        )
        record_model_build(model, package, version)
        verified = require_model_build(model, package, version)
        build.rename(destination)
    return ProjectModelPackage(
        destination / "model.json",
        destination / "package",
        verified["model_json_sha256"],
    )
