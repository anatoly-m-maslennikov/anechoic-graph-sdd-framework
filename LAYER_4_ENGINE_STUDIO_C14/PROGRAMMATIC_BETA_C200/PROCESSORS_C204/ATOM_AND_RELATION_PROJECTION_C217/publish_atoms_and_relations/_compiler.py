"""Invoke the trusted compiled C213 package and the C217 lowering, not carrier code."""

from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from ...PROJECT_MODEL_C213.lean_engine.model_build_receipt import require_model_build

SOURCES = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class ImageBasis:
    model: Path
    package: Path
    lean: Path
    formal_package: Path
    rule_package: Path

    def verify(self):
        version = subprocess.check_output([self.lean, "--version"], text=True).strip()
        verified = require_model_build(self.model, self.package, version)
        model = self.model.read_bytes()
        if sha256(model).hexdigest() != verified["model_json_sha256"]:
            raise ValueError("Image Model changed during verification")
        return VerifiedImage(verified["model_json_sha256"], json.loads(model))


@dataclass(frozen=True)
class VerifiedImage:
    basis: str
    document: dict


def compile_publication(image, arguments):
    with TemporaryDirectory(prefix="c217-plan-") as location:
        directory = Path(location)
        environment = {**os.environ, "LEAN_PATH": os.pathsep.join(map(str, (
            directory, image.formal_package, image.rule_package, image.package,
        )))}
        for name in ("BootstrapCarrierValidation", "NativePublicationRows"):
            subprocess.run([image.lean, "-DwarningAsError=true", "-o", directory / f"{name}.olean", f"{name}.lean"],
                           cwd=SOURCES, env=environment, check=True, capture_output=True, text=True)
        request, output = directory / "request.json", directory / "plan.json"
        request.write_text(json.dumps(arguments, ensure_ascii=False), encoding="utf-8")
        subprocess.run([image.lean, "-DwarningAsError=true", "--run", "BuildNativeProjection.lean", request, output],
                       cwd=SOURCES, env=environment, check=True, capture_output=True, text=True)
        return json.loads(output.read_bytes())
