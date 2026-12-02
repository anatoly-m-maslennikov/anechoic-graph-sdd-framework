"""Replay Current C59 SQL admission and C111 Status effects on disposable Projects."""

from asyncio import run
from contextlib import closing
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
from shutil import copy2, copytree, ignore_patterns
from tempfile import TemporaryDirectory
from threading import Thread
from time import monotonic, sleep
from types import SimpleNamespace

import duckdb
import pytest
import uvicorn
from starlette.applications import Starlette

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS import (
    atom_lifecycle_tools__shared as lifecycle,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    resolve_native_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.inventory__shared import (
    capture_native,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.providers.registry_lifecycle_provider import (
    NativeLifecycleProvider,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_query.query_database.sql_read import (
    sql_read_route,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.atom_staging import (
    stage_atoms,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.lifecycle_catalog import (
    publish_lifecycle_catalog,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.compiler import (
    write_model,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__shared import (
    compile_structure,
)

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.MANIFEST_RUNTIME_C62.model_host_CS2.model_host_CS2__shared import (
    reviewed_native_model,
)
from FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51.FEATURE_MODEL_VALIDATION.model_generation__pub import (
    open_admitted_model,
)

from test_an_t_4185_baseline import model_fixture


_SOURCE = Path(__file__).parent / "_anechoic_anechoic/ONTOLOGY_SCORE_C82"
_DRAFT = {
    "header": {
        "atom_family": "SPEC",
        "container": {"component": "C00"},
        "tier": 2,
        "context": {"lens": "DES"},
    },
    "summary": "Status replay",
}


def _prepare(directory):
    root, _ = model_fixture.project(directory)
    control = root / "_anechoic_anechoic"
    ontology = "CONTINUANT_PITCHFORK_C9"
    copytree(
        _SOURCE / ontology,
        control / ontology,
        ignore=ignore_patterns("09_archived", "01_draft"),
    )
    methodology = control / "OCCURRENT_METRONOME_C58/_DOM/MTD"
    methodology.mkdir(parents=True)

    for atom_id in ("AN-S-1604", "AN-S-1831"):
        (path,) = (_SOURCE / methodology.relative_to(control)).glob(
            f"{atom_id}-*.md"
        )
        copy2(path, methodology)

    selection = resolve_native_project(
        root,
        control.name,
        validate_manifest=reviewed_native_model().validate_manifest,
    )
    return selection


def _prepare_foreign(directory):
    root, _ = model_fixture.project(directory)
    (manifest,) = root.glob("*.md")
    text = manifest.read_text().replace("AN-S-1", "CA-S-1")
    manifest.unlink()
    manifest.with_name(manifest.name.replace("AN-S-1", "CA-S-1")).write_text(
        text.replace("prefix='AN'", "prefix='CA'")
    )
    control = root / "_anechoic_anechoic"
    installed = control / "000_ANECHOIC_framework"
    for layer in ("LAYER_1_META_ONTOLOGY_C9", "LAYER_2_META_METHODOLOGY_C58"):
        copytree(
            _SOURCE.parents[1] / layer,
            installed / layer,
            ignore=ignore_patterns("09_archived", "01_draft"),
        )
    project = resolve_native_project(
        root,
        control.name,
        validate_manifest=reviewed_native_model().validate_manifest,
    )
    assert project.project_prefix == "CA"
    return project


def _binding(project):
    return {
        "root": str(project.root),
        "control_root": str(project.control_root),
        "project_prefix": project.project_prefix,
        "manifest_path": str(project.manifest_path),
        "manifest_sha256": project.manifest_sha256,
    }


@pytest.fixture
def admitted(tmp_path, monkeypatch, request):
    prepare = getattr(request, "param", _prepare)
    project = prepare(tmp_path)
    output = tmp_path / "model"
    output.mkdir()
    fingerprint = write_model(output, project.control_root)
    raw = (output / "model.json").read_bytes()
    if project.project_prefix == "CA":
        assert json.loads(raw)["declarations"] is None
    pin = (output, fingerprint, sha256(raw).hexdigest())
    structure = output / "structure.json"
    with open_admitted_model(*pin) as model:
        structure.write_text(json.dumps(compile_structure(project, model)))
    project = replace(project, structure_snapshot=structure)
    database = tmp_path / "core.duckdb"
    with closing(duckdb.connect(str(database))) as writer:
        writer.execute("""
            CREATE TABLE main.atom_schema_issues (
                relative_path VARCHAR, filename VARCHAR, observed VARCHAR,
                issue_category VARCHAR, diagnostic VARCHAR, reference VARCHAR
            )
        """)

    def publish_sources(*, model_sha256=fingerprint):
        with closing(duckdb.connect(str(database))) as writer:
            writer.begin()
            publish_lifecycle_catalog(writer, pin, project)
            stage_atoms(
                writer,
                capture_native(project),
                project,
                model_sha256=model_sha256,
            )
            writer.commit()

    publish_sources()
    app = Starlette(
        routes=[
            sql_read_route(
                lambda: closing(duckdb.connect(str(database))),
                project.instance_id,
            )
        ]
    )
    with TemporaryDirectory(prefix="c59-status-", dir="/tmp") as socket_dir:
        socket = Path(socket_dir) / "c59.sock"
        server = uvicorn.Server(
            uvicorn.Config(app, uds=str(socket), log_level="error")
        )
        thread = Thread(target=server.run, daemon=True)
        thread.start()
        try:
            deadline = monotonic() + 5
            while (
                not server.started
                and thread.is_alive()
                and monotonic() < deadline
            ):
                sleep(0.02)
            assert server.started
            monkeypatch.setattr(
                lifecycle, "atom_lifecycle_read_mode", lambda: "filesystem"
            )
            yield project, socket, publish_sources
        finally:
            server.should_exit = True
            thread.join(5)
            assert not thread.is_alive()


def _draft(project, socket, arguments=_DRAFT):
    reply = lifecycle.invoke_sync(
        lifecycle.CREATE,
        arguments,
        socket,
        _binding(project),
        project.instance_id,
        current=True,
    )
    assert "error" not in reply, reply
    return reply["result"]["value"]["source"]


def _change(project, socket, draft, *, target="ready", bound_instance=None):
    return lifecycle.invoke_sync(
        lifecycle.CHANGE,
        {"atom_id": draft["ref_id"], "target_status": target},
        socket,
        _binding(project),
        bound_instance or project.instance_id,
        current=True,
    )


def _status_rule(project):
    (rule,) = project.control_root.glob(
        "OCCURRENT_METRONOME_C58/_DOM/MTD/AN-S-1604-*.md"
    )
    return rule


@pytest.mark.parametrize("family", ["SPEC", "TKT"])
def test_current_status_returns_exact_project_authority(
    admitted, tmp_path, family
):
    project, socket, _ = admitted
    if family == "TKT":
        draft = _draft(
            project,
            socket,
            {
                "header": {
                    "atom_family": "TKT",
                    "container": {"component": "C00"},
                    "priority": 2,
                    "context": {"template": "task"},
                },
                "summary": "Status replay task",
            },
        )
        reply = _change(project, socket, draft, target="in_queue")
        assert "error" not in reply, reply
        draft = reply["result"]["value"]["source"]["saved"]
    else:
        draft = _draft(project, socket)
    target = "ready" if family == "SPEC" else "active"
    provider = NativeLifecycleProvider(
        SimpleNamespace(
            selection=project,
            _native_query=SimpleNamespace(database_socket=socket),
        )
    )
    result = run(
        provider.call(
            lifecycle.CHANGE,
            {
                "atom_id": draft["ref_id"],
                "target_status": target,
            },
        )
    )
    source = result["source"]
    saved = source["saved"]
    assert (saved["status"], saved["version"], saved["updated_at"]) == (
        target,
        draft["version"],
        draft["updated_at"],
    )
    assert (project.root / saved["path"]).is_file()
    assert not (project.root / draft["path"]).exists()
    receipt = source["status_authority"]
    assert receipt["project"] == project.instance_id
    assert receipt["manifest_ref"] == project.manifest_ref
    assert receipt["manifest_sha256"] == project.manifest_sha256
    assert (
        receipt["catalog_generation"]
        == result["publication"]["input_generation"]
    )
    assert receipt["source_generation"] and receipt["model_sha256"]
    assert receipt["policy"] == "direct_atom_status"
    assert {
        item["ref"].partition("@")[0] for item in receipt["specifications"]
    } == {
        "AN-S-1604",
        "AN-S-1831",
        "AN-S-2125",
        "AN-S-4913",
        "AN-S-4914",
    }
    for item in receipt["specifications"]:
        path = project.root / item["path"]
        assert sha256(path.read_bytes()).hexdigest() == item["sha256"]
    assert receipt["transition"] == {
        "family": family,
        "template": "task" if family == "TKT" else None,
        "from": "in_queue" if family == "TKT" else "draft",
        "to": target,
    }
    (tmp_path / "status-receipt.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("unavailable", "Transition draft"),
        ("modified", "changed or is invalid"),
        ("deleted", "pinned Current Status Specification is missing"),
        ("missing", "Missing Current Status Specifications"),
        ("ambiguous", "Ambiguous Current Status Specification"),
        (
            "unpublished_duplicate",
            "Ambiguous or changed Current Status Specification",
        ),
        ("stale", "Current Status authority changed before effects"),
        ("stale_model", "Current Status authority is missing or stale"),
        ("wrong_project", "differs from the Project binding"),
    ],
)
def test_refused_current_status_keeps_carriers(
    admitted, tmp_path, monkeypatch, case, message
):
    project, socket, publish_sources = admitted
    draft = _draft(project, socket)
    source = project.root / draft["path"]
    rule = _status_rule(project)
    if case == "modified":
        rule.write_bytes(rule.read_bytes() + b"\n")
    if case in {"missing", "deleted"}:
        rule.unlink()
    if case in {"ambiguous", "unpublished_duplicate"}:
        rule.with_name("AN-S-1604-MTD--duplicate.md").write_bytes(
            rule.read_bytes()
        )
    if case in {"missing", "ambiguous"}:
        publish_sources()
    if case == "stale_model":
        publish_sources(model_sha256="0" * 64)
    if case == "stale":
        real_validate = lifecycle.validate_candidate

        def validate(*args, **kwargs):
            real_validate(*args, **kwargs)
            publish_sources()

        monkeypatch.setattr(lifecycle, "validate_candidate", validate)
    bound_instance = project.instance_id
    if case == "wrong_project":
        other = _prepare(tmp_path / "other")
        assert other.manifest_sha256 == project.manifest_sha256
        other_source = other.root / draft["path"]
        other_source.parent.mkdir(parents=True)
        other_source.write_bytes(source.read_bytes())
        project = other
    before = {
        path.relative_to(project.root): path.read_bytes()
        for path in project.root.rglob("*.md")
    }
    reply = _change(
        project,
        socket,
        draft,
        target="done" if case == "unavailable" else "ready",
        bound_instance=bound_instance,
    )
    assert message in reply.get("error", {}).get("message", ""), reply
    assert before == {
        path.relative_to(project.root): path.read_bytes()
        for path in project.root.rglob("*.md")
    }


@pytest.mark.parametrize(
    "admitted", [_prepare, _prepare_foreign], indirect=True, ids=["AN", "CA"]
)
def test_direct_current_status_for_each_project(admitted, tmp_path):
    project, socket, _ = admitted
    draft = _draft(project, socket)
    reply = _change(project, socket, draft)
    assert "error" not in reply, reply
    result = reply["result"]["value"]
    source = result["source"]
    saved = source["saved"]
    assert (saved["status"], saved["version"], saved["updated_at"]) == (
        "ready",
        draft["version"],
        draft["updated_at"],
    )
    assert saved["ref_id"].startswith(project.project_prefix + "-S-")
    assert (project.root / saved["path"]).is_file()
    assert not (project.root / draft["path"]).exists()
    receipt = source["status_authority"]
    assert receipt["project"] == project.instance_id
    assert receipt["manifest_sha256"] == project.manifest_sha256
    assert (
        receipt["catalog_generation"]
        == result["publication"]["input_generation"]
    )
    assert receipt["source_generation"] and receipt["model_sha256"]
    assert receipt["policy"] == "direct_atom_status"
    if project.project_prefix == "CA":
        assert receipt["authority_owner"] == "framework"
        assert receipt["specifications"] == []
        framework = receipt["framework"]
        assert framework["version"] == 1
        assert framework["model_sha256"] == receipt["model_sha256"]
        assert len(framework["framework_sha256"]) == 64
        assert {pin["ref"] for pin in framework["specifications"]} == {
            "AN-S-2125@13",
            "AN-S-4913@7",
            "AN-S-4914@6",
            "AN-S-1604@41",
            "AN-S-1831@3",
        }
        assert not list(project.control_root.glob("*_C9"))
        for pin in framework["specifications"]:
            file = (
                project.control_root / framework["installation"] / pin["path"]
            )
            assert sha256(file.read_bytes()).hexdigest() == pin["sha256"]
    else:
        assert receipt["authority_owner"] == "project"
        assert len(receipt["specifications"]) == 5
    (tmp_path / "direct-status-receipt.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )


@pytest.mark.parametrize(
    "admitted", [_prepare_foreign], indirect=True, ids=["CA"]
)
@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("wrong_project", "differs from the Project binding"),
        ("stale_model", "Current Status authority is missing or stale"),
        ("stale_catalog", "Current Status authority changed before effects"),
        (
            "missing_policy",
            "Missing delivered Framework Status Specifications",
        ),
        ("changed_policy", "changed delivered Status Specification"),
        (
            "changed_installation",
            "Delivered Framework Status authority changed",
        ),
        ("wrong_installation", "no admitted Framework Status authority"),
        ("project_override", "Project Model selection changed"),
    ],
)
def test_foreign_status_refusal_preserves_bytes(
    admitted, tmp_path, monkeypatch, case, message
):
    project, socket, publish_sources = admitted
    draft = _draft(project, socket)
    instance = project.instance_id
    installed = project.control_root / "000_ANECHOIC_framework"
    (rule,) = installed.rglob("AN-S-1604-*.md")
    if case == "wrong_project":
        other = _prepare_foreign(tmp_path / "other")
        assert other.manifest_sha256 == project.manifest_sha256
        destination = other.root / draft["path"]
        destination.parent.mkdir(parents=True, exist_ok=True)
        copy2(project.root / draft["path"], destination)
        project = other
    elif case == "stale_model":
        publish_sources(model_sha256="0" * 64)
    elif case == "missing_policy":
        rule.unlink()
    elif case == "wrong_installation":
        historical = _SOURCE / "OCCURRENT_METRONOME_C58/09_archived"
        (old,) = historical.glob("AN-S-1604@40-*.md")
        copy2(old, rule)
        publish_sources()
    elif case == "project_override":
        (project.control_root / "CONTINUANT_PITCHFORK_C9").mkdir()
    elif case == "changed_installation":
        (unrelated,) = installed.rglob("AN-S-1846-*.md")
        unrelated.write_bytes(unrelated.read_bytes() + b"\n")
    elif case in {"changed_policy", "stale_catalog"}:
        validate_candidate = lifecycle.validate_candidate

        def validate_then_change(*args, **kwargs):
            validate_candidate(*args, **kwargs)
            if case == "stale_catalog":
                publish_sources()
            else:
                rule.write_bytes(rule.read_bytes() + b"\n")
                expected[rule.relative_to(project.root)] = rule.read_bytes()

        monkeypatch.setattr(
            lifecycle, "validate_candidate", validate_then_change
        )

    def snapshot():
        return {
            path.relative_to(project.root): path.read_bytes()
            for path in project.root.rglob("*.md")
        }

    expected = snapshot()
    reply = _change(project, socket, draft, bound_instance=instance)
    assert message in reply.get("error", {}).get("message", ""), reply
    assert snapshot() == expected
