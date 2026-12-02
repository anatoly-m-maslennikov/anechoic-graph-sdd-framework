"""AN-T-4185 baseline against 74924161af, using Current contracts only."""

import json
import sys
from hashlib import sha256
from importlib import import_module
from pathlib import Path, PurePosixPath
from types import SimpleNamespace

from pydantic.dataclasses import dataclass
from unittest.mock import Mock

import duckdb
import pytest
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.lifecycle_catalog__pub import (
    read_catalog,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.carrier_read__pub import (
    parse_carrier,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.formal_claim__pub import (
    formal_claim,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.model_capture import (
    model_inputs,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.inventory__shared import (
    capture_native,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.components.component_manifest__pub import (
    component_contract_fences,
    parse_component_manifest,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.component_rename__pub import (
    ComponentDirectoryGrant,
    ComponentRename,
    rename_component_directory,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.lifecycle_catalog import (
    publish_lifecycle_catalog,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_MODEL_VALIDATION.model_generation__pub import (
    open_serialized_model,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__manifests import (
    component_formal_input,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__rows import (
    compile_structure_rows,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_PROJECT_STRUCTURE_C93__tests.structure_fixtures import (
    CANONICAL_BODY,
    COMPONENT,
    LEGACY_COMPONENT,
)

model_fixture = import_module(
    "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51."
    "FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1__tests."
    "ingestion._model_ingestion_fixture"
)
model_sources = import_module(
    "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51."
    "FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1__tests."
    "sources.test_active_model_sources"
)
model_formal_input = model_sources.sources.model_formal_input
orchestrator = import_module(
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
    "FEATURE_IWE_CONSOLE_BACKEND.ORCHESTRATOR_C66.ORCHESTRATOR_C66__shared"
)

MODEL_BODY = """## Claim scope

MODEL//ANECHOIC <+ Atom

## Claim

Prose before the formal declaration.

### Formal Claim

```python
from anechoic.formal_claims import declare_entity
declare_entity(entity_name='Atom')
```
"""


@pytest.fixture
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


def test_model_claim_differs_from_current_reuse_witness(project, formal_hash):
    prose = MODEL_BODY.replace("Prose before", "Revised wording before")
    formal = MODEL_BODY.replace("entity_name='Atom'", "entity_name='Other'")

    ontology = project.control_root / "META_ONTOLOGY_C9"
    ontology.mkdir()
    path = ontology / "AN-S-2-SPEC--atom.md"
    header, _, _ = model_sources.carrier(identifier="AN-S-2").partition(
        "## Claim scope"
    )

    def selected_rows(body, version=1):
        path.write_text(
            header.replace("version: 1", f"version: {version}") + body
        )
        captured = model_inputs(project, capture_native(project))
        assert captured["has_c9"] and not captured["issues"]
        return list(captured["rows"])

    original_rows = selected_rows(MODEL_BODY)
    prose_rows = selected_rows(prose)
    formal_rows = selected_rows(formal)
    revised_rows = selected_rows(prose, version=2)
    assert revised_rows[0]["exact_ref"] != original_rows[0]["exact_ref"]

    def model_hash(rows):
        return formal_hash(model_formal_input(rows, has_c9=True))

    assert (
        model_hash(original_rows)
        == model_hash(prose_rows)
        == model_hash(revised_rows)
    )
    assert model_hash(original_rows) != model_hash(formal_rows)
    assert len(original_rows) == len(prose_rows) == len(formal_rows) == 1
    assert formal_claim(original_rows[0]["body"]) == formal_claim(
        prose_rows[0]["body"]
    )
    assert formal_claim(prose_rows[0]["body"]) != formal_claim(
        formal_rows[0]["body"]
    )
    inputs = model_fixture.model_ingestion.ModelInputs(
        rows=original_rows,
        has_c9=True,
        issues=[],
        accepted_model=None,
        compiler_sha256=model_fixture.COMPILER_SHA256,
    )
    witness = model_fixture.model_ingestion._inputs_sha256
    baseline = witness(inputs)
    inputs.rows[0].body = prose_rows[0]["body"]
    assert witness(inputs) != baseline
    path.unlink()
    assert model_inputs(project, capture_native(project))["rows"] == ()
    assert model_hash(original_rows) != model_hash(())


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


@pytest.fixture
def project(tmp_path):
    root, digest = model_fixture.project(tmp_path)
    (manifest_path,) = root.glob("*.md")
    selected = ProjectFixture(
        root=root,
        control_root=root / "_anechoic_anechoic",
        manifest_path=manifest_path,
        manifest_sha256=digest,
        project_prefix="AN",
    )
    return selected


def test_structure_prose_formal_and_complete_removal_from_captured_rows(
    project, accepted, formal_hash
):
    folder = project.control_root / "01_TIER_1_ARCHITECTURE"
    folder.mkdir()
    path = folder / COMPONENT.name
    observed = project.control_root / "LAYER_4_ENGINE_STUDIO_C14"
    observed.mkdir()
    (observed / "AN-S-2-SPEC--probe.md").write_text(
        model_sources.carrier(identifier="AN-S-2").replace(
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
        with open_serialized_model(accepted[3]) as model:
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
        return formal_hash(component_formal_input(path, carrier, "C00", "AN"))

    path.write_text(f"---{header}---\n\n{CANONICAL_BODY}")
    initial = capture()
    initial_hash = component_hash()
    prose = CANONICAL_BODY.replace("Provide the engine.", "Run the engine.")
    path.write_text(f"---{header}---\n\n{prose}")
    after_prose = compile_captured(capture())["components"]["C14"]
    assert component_hash() == initial_hash
    revised = header.replace("version: 4", "version: 5")
    path.write_text(f"---{revised}---\n\n{prose}")
    assert component_hash() == initial_hash
    formal = prose.replace("name='Engine Studio'", "name='Engine Workshop'")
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


def test_structure_contract_fence_is_distinct_from_component_fields(
    tmp_path, formal_hash
):
    path = tmp_path / COMPONENT.name
    _, header, _ = LEGACY_COMPONENT.split("---", 2)
    header = header.replace("tier: 4", "tier: 1")

    def component_hash(body):
        carrier = parse_carrier(f"---{header}---\n\n{body}".encode(), path)
        return formal_hash(component_formal_input(path, carrier, "C00", "AN"))

    changed = CANONICAL_BODY.replace("declare_contract()", "declare_other()")
    assert parse_component_manifest(
        CANONICAL_BODY
    ) == parse_component_manifest(changed)
    assert component_contract_fences(
        CANONICAL_BODY
    ) != component_contract_fences(changed)
    assert component_hash(CANONICAL_BODY) != component_hash(changed)
    assert component_hash(CANONICAL_BODY) == component_hash(
        CANONICAL_BODY.replace(
            "Declare Engine Studio", "Describe Engine Studio"
        )
    )


def test_model_typed_and_project_config_inputs(project, formal_hash):
    typed_dir = project.control_root / "META_ONTOLOGY_C9" / "_DES"
    custom_dir = project.control_root / "__PROJECT_CONFIG" / "CUSTOM_MODEL"
    typed_dir.mkdir(parents=True)
    custom_dir.mkdir(parents=True)
    typed = typed_dir / "AN-S-2-SPEC--content.md"
    custom = custom_dir / "AN-C-1-MODEL_MANIFEST--node.md"
    typed_text = (
        model_sources.carrier(
            "AN-S-2", subject="MODEL//ANECHOIC <+ Atom.Content"
        )
        .replace("  lens: SPEC", "  lens: DES\n  template: manifest_property")
        .replace(
            "## Claim\n\n### Formal Claim\n\n```python\n"
            + model_sources.CLAIM,
            "## Purpose\n\nTyped fields.\n\n"
            "## Formal Manifest\n\n```python anechoic-edsl\n"
            "from anechoic.model import Atom, Property\n"
            "class Content(Property):\n    bearer = Atom\n"
            "    value_cardinality = 0\n",
        )
    )
    custom_text = model_sources.custom_carrier()
    typed.write_text(typed_text)
    custom.write_text(custom_text)

    def selected_hash():
        captured = model_inputs(project, capture_native(project))
        assert not captured["issues"] and len(captured["rows"]) == 2
        payload = model_formal_input(captured["rows"], has_c9=True)
        assert payload == model_formal_input(
            reversed(captured["rows"]), has_c9=True
        )
        return formal_hash(payload)

    initial = selected_hash()
    typed.write_text(typed_text.replace("Typed fields.", "Revised prose."))
    custom.write_text(custom_text.replace("Semantics.", "Revised prose."))
    assert selected_hash() == initial
    typed.write_text(
        typed_text.replace("value_cardinality = 0", "value_cardinality = 1")
    )
    assert selected_hash() != initial
    typed.write_text(typed_text)
    custom.write_text(
        custom_text.replace(
            "MODEL//ANECHOIC <+ Node", "MODEL//ANECHOIC <+ Other"
        )
    )
    assert selected_hash() != initial
    custom.write_text(custom_text.replace("```python", "```javascript"))
    with pytest.raises(ValueError, match="one Python fence"):
        selected_hash()


@pytest.fixture
def accepted(project, tmp_path):
    inputs = {
        "rows": [],
        "has_c9": False,
        "issues": [],
        "accepted_model": None,
        "compiler_sha256": model_fixture.COMPILER_SHA256,
    }
    stage = tmp_path / "admitted"
    result = model_fixture.compile_model(
        project.root, project.manifest_sha256, stage, inputs
    )
    assert result.returncode == 0, result.stderr
    return (
        inputs,
        stage,
        json.loads(result.stdout),
        json.loads((stage / "model.json").read_text()),
    )


def test_failed_model_attempt_and_retry_bind_the_same_admitted_model(
    project, accepted, tmp_path
):
    inputs, stage, _, descriptor = accepted
    original = (stage / "model.json").read_bytes()
    for attempt in range(2):
        candidate = tmp_path / f"rejected-{attempt}"
        result = model_fixture.compile_model(
            project.root,
            project.manifest_sha256,
            candidate,
            {**inputs, "has_c9": True, "accepted_model": descriptor},
        )
        assert result.returncode == 0, result.stderr
        output = json.loads(result.stdout)
        assert (
            "No active Model Claims"
            in output["model_diagnostics"][0]["message"]
        )
        assert (stage / "model.json").read_bytes() == original
        with open_serialized_model(
            json.loads((candidate / "model.json").read_text())
        ) as model:
            assert model.fingerprint == descriptor["model_sha256"]


def test_released_lifecycle_catalog_survives_database_reconnect(
    project, accepted, tmp_path
):
    _, stage, output, descriptor = accepted
    snapshot = tmp_path / "structure.json"
    snapshot.write_text(json.dumps(output["structure"]))
    project.structure_snapshot = snapshot
    project.instance_id = "checkpoint-project"
    project.manifest_ref = output["structure"]["project"]["ref"]
    pin = (
        stage,
        descriptor["model_sha256"],
        sha256((stage / "model.json").read_bytes()).hexdigest(),
    )
    database = str(tmp_path / "project.duckdb")
    query = "SELECT id FROM main.int_lifecycle_generation"
    with duckdb.connect(database) as writer:
        publish_lifecycle_catalog(writer, pin, project)
        before = writer.execute(query).fetchone()
        project.manifest_sha256 = "0" * 64
        with pytest.raises(
            ValueError, match="Structure differs from the Project binding"
        ):
            publish_lifecycle_catalog(writer, pin, project)
        assert writer.execute(query).fetchone() == before
        project.manifest_sha256 = output["structure"]["project"]["sha256"]
    with duckdb.connect(database) as restarted:
        catalog = read_catalog(
            Mock(select=lambda sql: restarted.execute(sql).fetchall())
        )
        assert (catalog.generation,) == before
        assert (
            catalog.model["model_sha256"] == catalog.structure["model_sha256"]
        )
        assert set(catalog.components) == {"C00"}


def test_retrying_a_completed_directory_move_preserves_files(tmp_path):
    root = tmp_path.resolve()
    control = PurePosixPath(".anechoic_test")
    source = control / "LAYER_1_OLD_C14"
    destination = control / "LAYER_1_NEW_C14"
    (root / source).mkdir(parents=True)
    (root / source / COMPONENT.name).write_text(LEGACY_COMPONENT)
    info = (root / source).stat()
    witness = f"{info.st_dev}:{info.st_ino}"
    basis = ("source-generation", "catalog-generation")
    selection = SimpleNamespace(
        root=root,
        instance_id="project",
        manifest_sha256="manifest",
        control_relative=control,
        parameters={
            "project": {"component_destinations": {"C14": destination.name}}
        },
    )
    plan = ComponentRename("project", "C14", source, destination, witness)
    grant = ComponentDirectoryGrant(
        root, "project", "manifest", "C14", source, destination, basis
    )
    first = rename_component_directory(
        plan, basis, grant=grant, selection=selection
    )
    assert (
        rename_component_directory(plan, basis, grant=grant, selection=selection)
        == first
    )
    assert not (root / source).exists()
    assert (root / destination / COMPONENT.name).read_text() == LEGACY_COMPONENT


def test_orchestrator_can_retry_worker_but_history_is_process_local(tmp_path):
    owner = orchestrator.Orchestrator()
    for code, status in (
        ("raise SystemExit(2)", "failed"),
        ("pass", "completed"),
    ):
        owner.run_worker(
            "structure_refresh",
            [sys.executable, "-B", "-c", code],
            cwd=tmp_path,
            env=None,
            timeout=5,
        )
        assert owner.worker_runs()["latest"][0]["status"] == status
    assert orchestrator.Orchestrator().worker_runs() == {
        "active": [],
        "latest": [],
    }
