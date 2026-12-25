"""Compile an admitted Project(Config) declaration against the verified Canonical build."""

import argparse
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from .model_build_receipt import require_model_build
from .project_declarations import (
    AdmittedProjectDeclaration,
    SourceRevision,
    compile_project_declarations,
)

DECLARATION = """## Summary

Project Axiom

## Meaning

An additional Project Specification Template.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_specification_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration

open Anechoic.Model

def projectAxiom : AtomTemplate where
  name := "Project Axiom"
  token := "project_axiom"
  scope := .project
  parent := spec_atom_family.node_ref
  sections := ["Project Axiom Text"]
```
"""

CONSUMER = """import effective_project_model

open Anechoic.Model Anechoic.Model.Stage2

#guard (lookup_template .spec .project "project_axiom").isNone
#guard ((lookup_template .spec .project "project_axiom" effective_project_templates).map (·.sections)) ==
  some ["Project Axiom Text"]
"""


def check(lean: Path, model: Path, package: Path) -> None:
    version = subprocess.check_output([lean, "--version"], text=True).strip()
    canonical = require_model_build(model, package, version)
    with TemporaryDirectory(prefix="c213-project-package-test-") as scratch:
        root = Path(scratch)
        source = SourceRevision(
            "control/__PROJECT_CONFIG/AN-PC-101.md", "AN-PC-101@1"
        )
        declaration = AdmittedProjectDeclaration(
            source,
            "PackageAxiomFixture",
            "model_declaration",
            "ONT/CONT",
            DECLARATION,
        )
        result = compile_project_declarations(
            lean, model, package, (declaration,), root / "effective"
        )
        assert result.basis != canonical["model_json_sha256"]
        assert (
            require_model_build(result.model, result.package, version)[
                "model_json_sha256"
            ]
            == result.basis
        )
        assert require_model_build(model, package, version) == canonical
        try:
            expected = json.loads(model.read_bytes())["templates"]
            *templates, added = json.loads(result.model.read_bytes())[
                "templates"
            ]
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise ValueError("Invalid C213 Template export") from error
        assert (
            templates == expected
            and added["id"] == "project_axiom"
            and added["sections"] == ["Project Axiom Text"]
        )
        consumer = root / "Consumer.lean"
        consumer.write_text(CONSUMER, encoding="utf-8")
        subprocess.run(
            [lean, "-DwarningAsError=true", consumer.name],
            cwd=root,
            env={**os.environ, "LEAN_PATH": str(result.package)},
            check=True,
        )
    print(
        "PASS sealed effective C213 package with changed Model and separately loaded validator"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("lean", "model", "package"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    check(
        *(
            path.resolve(strict=True)
            for path in (args.lean, args.model, args.package)
        )
    )


if __name__ == "__main__":
    main()
