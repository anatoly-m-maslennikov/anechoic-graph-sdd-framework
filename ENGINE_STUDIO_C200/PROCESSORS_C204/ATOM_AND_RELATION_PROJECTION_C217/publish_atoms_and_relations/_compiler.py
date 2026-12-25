"""Invoke the trusted compiled C213 package and the C217 lowering, not carrier code."""

import json
import os
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

from ...PROJECT_MODEL_C213.lean_engine.model_build_receipt import (
    require_model_build,
)
from ...PROJECT_MODEL_C213.lean_engine.project_model_package import ENTRY

SOURCES = Path(__file__).resolve().parents[1]


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ImageBasis:
    model: InstanceOf[Path]
    package: InstanceOf[Path]
    lean: InstanceOf[Path]
    formal_package: InstanceOf[Path]
    rule_package: InstanceOf[Path]
    effective_project_model: bool = False

    def verify(self):
        version = subprocess.check_output(
            [self.lean, "--version"], text=True
        ).strip()
        verified = require_model_build(self.model, self.package, version)
        if (
            self.package / f"{ENTRY}.olean"
        ).is_file() != self.effective_project_model:
            raise ValueError(
                "C213 validator entry does not match the selected Model mode"
            )
        model = self.model.read_bytes()
        if sha256(model).hexdigest() != verified["model_json_sha256"]:
            raise ValueError("Image Model changed during verification")
        try:
            document = json.loads(model)
        except (ValueError, UnicodeError) as error:
            raise ValueError("Invalid paired C213 Model document") from error
        return VerifiedImage(
            verified["model_json_sha256"],
            document,
            verified["build_receipt_sha256"],
        )


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class VerifiedImage:
    basis: str
    document: dict[str, object]
    package_receipt: str

    def recheck(self, image: ImageBasis) -> None:
        if image.verify() != self:
            raise ValueError(
                "Paired C213 Model or validator changed before dispatch"
            )


def write_model_launcher(
    image: ImageBasis, source: Path, launcher: Path, entry: str
) -> None:
    imports, additions = (
        (f"import {ENTRY}\n", "effective_project_templates")
        if image.effective_project_model
        else ("", "[]")
    )
    launcher.write_text(
        imports
        + source.read_text(encoding="utf-8")
        + f"\ndef main := {entry} {additions}\n",
        encoding="utf-8",
    )


def compile_publication(image, arguments):
    with TemporaryDirectory(prefix="c217-plan-") as location:
        directory = Path(location)
        environment = {
            **os.environ,
            "LEAN_PATH": os.pathsep.join(
                map(
                    str,
                    (
                        directory,
                        image.formal_package,
                        image.rule_package,
                        image.package,
                    ),
                )
            ),
        }
        for name in ("BootstrapCarrierValidation", "NativePublicationRows"):
            subprocess.run(
                [
                    image.lean,
                    "-DwarningAsError=true",
                    "-o",
                    directory / f"{name}.olean",
                    f"{name}.lean",
                ],
                cwd=SOURCES,
                env=environment,
                check=True,
                capture_output=True,
                text=True,
            )
        request, output = directory / "request.json", directory / "plan.json"
        request.write_text(
            json.dumps(arguments, ensure_ascii=False), encoding="utf-8"
        )
        launcher = directory / "RunNativeProjection.lean"
        write_model_launcher(
            image,
            SOURCES / "BuildNativeProjection.lean",
            launcher,
            "runProjection",
        )
        subprocess.run(
            [
                image.lean,
                "-DwarningAsError=true",
                "--run",
                launcher,
                request,
                output,
            ],
            cwd=directory,
            env=environment,
            check=True,
            capture_output=True,
            text=True,
        )
        try:
            return json.loads(output.read_bytes())
        except (OSError, ValueError) as error:
            error.add_note("While reading the C217 publication plan")
            raise
