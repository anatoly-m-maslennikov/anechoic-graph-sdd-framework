"""Compile captured Component rows with the admitted Project Model."""

from contextlib import contextmanager
import json
import sys
import os
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from pydantic.dataclasses import dataclass

import duckdb

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.carrier_read__pub import (
    parse_carrier,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.model_capture import (
    model_inputs,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.inventory__shared import (
    capture_native,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_MODEL_VALIDATION.FEATURE_MODEL_VALIDATION__shared import (
    open_serialized_model,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__manifests import (
    component_formal_input,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__rows import (
    compile_structure_rows,
)
from .structure_fixtures import (
    CANONICAL_BODY,
    COMPONENT,
    LEGACY_COMPONENT,
    ROOT,
)

ENGINE = ROOT / "LAYER_4_ENGINE_STUDIO_C14"
COMPILER = "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.compile_project__pub"
COMPILER_SHA256 = "a" * 64

CLAIM = (
    "from anechoic.formal_claims import declare_entity\n"
    "declare_entity(entity_name='Atom')\n"
)


def carrier_fixture(
    identifier="AN-S-1",
    subject="MODEL//ANECHOIC <+ Atom",
    status="active",
    version=1,
):
    return (
        f"---\nidentity:\n  atom_id: {identifier}\ncontext:\n"
        "  container:\n    component: C9\n"
        f"  viewpoint: SPEC\nstate:\n  status: {status}\n"
        f"  version: {version}\n---\n"
        f"## Claim scope\n\n{subject}\n\n## Claim\n\n"
        f"### Formal Claim\n\n```python\n{CLAIM}```\n"
    )


def _write_project(directory):
    root = Path(directory).resolve() / "project"
    (root / "_anechoic_anechoic").mkdir(parents=True)
    manifest = root / "AN-S-1-SPEC-PROJECT_MANIFEST--declare-anechoic.md"
    manifest.write_text(
        "---\natom_family: SPEC\natom_id: AN-S-1\n"
        "container:\n  component: C00\ntier: -1\n"
        "context:\n  template: project_manifest\n  viewpoint: SPEC\n"
        "state:\n  status: active\n  version: 1\n"
        "  updated_at: '2026-11-19T00:00:00Z'\n---\n"
        "\n## Summary\n\nAnechoic\n\n"
        "## Claim\n\n### Formal Claim\n\n```python\n"
        "from anechoic.formal_claims import declare_entity\n"
        "from anechoic.model import ProjectManifest\n"
        "declare_entity(entity_name='Project Manifest', "
        "instance=ProjectManifest(name='Anechoic', prefix='AN'))\n```\n"
    )
    return root, sha256(manifest.read_bytes()).hexdigest()


def compile_model(root, digest, stage, payload):
    stage = stage.resolve()
    stage.mkdir()
    command = [
        sys.executable,
        "-B",
        "-P",
        "-m",
        COMPILER,
        str(root),
        "_anechoic_anechoic",
        digest,
        str(stage),
        "--ingested-model",
        "--attest-model",
    ]
    return subprocess.run(
        command,
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        cwd=ENGINE,
        env={**os.environ, "PYTHONPATH": str(ENGINE)},
        check=False,
    )


@contextmanager
def formal_hash():
    with duckdb.connect(config={"threads": 1}) as connection:
        connection.execute(
            "CREATE TEMP TABLE input_for_test (payload VARCHAR)"
        )
        connection.execute(
            "CREATE TEMP VIEW hash_for_test AS "
            "SELECT sha256(payload) AS digest FROM input_for_test"
        )

        def digest(payload):
            connection.execute("DELETE FROM input_for_test")
            connection.execute(
                "INSERT INTO input_for_test VALUES (?)", [payload]
            )
            return connection.execute(
                "SELECT digest FROM hash_for_test"
            ).fetchone()[0]

        yield digest


@dataclass
class ProjectFixture:
    root: Path
    control_root: Path
    manifest_path: Path
    manifest_sha256: str
    project_prefix: str
    instance_id: str | None = None
    manifest_ref: str | None = None
    structure_snapshot: Path | None = None


def _project(tmp_path):
    root, digest = _write_project(tmp_path)
    (manifest_path,) = root.glob("*.md")
    selected = ProjectFixture(
        root=root,
        control_root=root / "_anechoic_anechoic",
        manifest_path=manifest_path,
        manifest_sha256=digest,
        project_prefix="AN",
    )
    return selected


def accepted(project, tmp_path):
    inputs = {
        "rows": [],
        "has_c9": False,
        "issues": [],
        "accepted_model": None,
        "compiler_sha256": COMPILER_SHA256,
    }
    stage = tmp_path / "admitted"
    result = compile_model(
        project.root, project.manifest_sha256, stage, inputs
    )
    assert result.returncode == 0, result.stderr
    return (
        inputs,
        stage,
        json.loads(result.stdout),
        json.loads((stage / "model.json").read_text()),
    )


class CapturedStructureRowsTests(TestCase):
    def test_structure_prose_formal_and_complete_removal_from_captured_rows(
        self,
    ):
        tmp_path = Path(self.enterContext(TemporaryDirectory()))
        selected = _project(tmp_path)
        admitted = accepted(selected, tmp_path)
        digest = self.enterContext(formal_hash())
        project = selected
        folder = project.control_root / "01_TIER_1_ARCHITECTURE"
        folder.mkdir()
        path = folder / COMPONENT.name
        observed = project.control_root / "LAYER_4_ENGINE_STUDIO_C14"
        observed.mkdir()
        (observed / "AN-S-2-SPEC--probe.md").write_text(
            carrier_fixture(identifier="AN-S-2").replace(
                "component: C9", "component: C14"
            )
        )
        _, header, _ = LEGACY_COMPONENT.split("---", 2)
        header = header.replace("tier: 4", "tier: 1")

        def capture():
            captured = capture_native(project)
            assert not captured.errors and not captured.ingestion_issues
            return model_inputs(project, captured, include_spec_rows=True)[
                "spec_rows"
            ]

        def compile_captured(rows):
            with open_serialized_model(admitted[3]) as model:
                return compile_structure_rows(
                    project.root,
                    project.control_root.name,
                    project.manifest_sha256,
                    model,
                    rows,
                    manifest_path=project.manifest_path.name,
                )

        def component_hash():
            carrier = parse_carrier(path.read_bytes(), path)
            return digest(component_formal_input(path, carrier, "C00", "AN"))

        path.write_text(f"---{header}---\n\n{CANONICAL_BODY}")
        initial = capture()
        initial_hash = component_hash()
        prose = CANONICAL_BODY.replace(
            "Provide the engine.", "Run the engine."
        )
        path.write_text(f"---{header}---\n\n{prose}")
        after_prose = compile_captured(capture())["components"]["C14"]
        assert component_hash() == initial_hash
        revised = header.replace("version: 4", "version: 5")
        path.write_text(f"---{revised}---\n\n{prose}")
        assert component_hash() == initial_hash
        formal = prose.replace(
            "name='Engine Studio'", "name='Engine Workshop'"
        )
        path.write_text(f"---{header}---\n\n{formal}")
        after_formal = compile_captured(capture())["components"]["C14"]
        assert component_hash() != initial_hash
        path.unlink()

        before = compile_captured(initial)["components"]["C14"]
        assert before["fields"] == after_prose["fields"]
        assert before["purpose"] != after_prose["purpose"]
        assert before["sha256"] != after_prose["sha256"]
        assert after_formal["fields"]["name"] == "Engine Workshop"
        assert (
            before["spec_directory"]
            == after_formal["spec_directory"]
            == observed.name
        )
        assert "C14" not in compile_captured(capture())["components"]
