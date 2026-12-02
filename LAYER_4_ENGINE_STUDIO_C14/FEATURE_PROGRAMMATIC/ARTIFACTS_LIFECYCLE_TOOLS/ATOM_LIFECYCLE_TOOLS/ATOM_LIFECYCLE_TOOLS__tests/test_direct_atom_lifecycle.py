import asyncio
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path

import pytest

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS import (
    atom_lifecycle_tools__shared as lifecycle_direct,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY import database_reader__pub


def _model():
    root = "Graph/Node//Artifact//SSOT//Prescribed/Content/Atom"
    return {
        "bindings": {
            "declarations": [
                [
                    root + "//Specification.Header.State.Status",
                    {
                        "arguments": {
                            "allowed_values": [
                                "draft",
                                "ready",
                                "active",
                                "archived",
                            ]
                        }
                    },
                ],
            ],
            "endpoints": {},
        },
    }


@pytest.fixture
def tool_app(tmp_path, monkeypatch):
    control = tmp_path / ".anechoic_fixture"
    control.mkdir()
    queries = []
    manifest = tmp_path / "manifest"
    manifest.write_bytes(b"Bound Project Manifest\n")
    digest = sha256(manifest.read_bytes()).hexdigest()

    class Kernel:
        def __init__(self, path, instance, *, timeout):
            assert path == "db.sock" and instance == "project-1"

        def select(self, sql):
            queries.append(sql)
            return [
                [
                    "catalog-1",
                    json.dumps(_model()),
                    json.dumps({"project": {}}),
                    json.dumps(
                        [
                            {
                                "component_id": "C00",
                                "parent": None,
                                "source_path": None,
                                "fields": None,
                                "extra": None,
                                "ref": "AN-S-1@1",
                                "sha256": digest,
                            }
                        ]
                    ),
                ]
            ]

    engine = next(
        p
        for p in Path(__file__).resolve().parents
        if p.name == "LAYER_4_ENGINE_STUDIO_C14"
    )
    monkeypatch.setenv("PYTHONPATH", str(engine))
    monkeypatch.setattr(database_reader__pub, "KernelRead", Kernel)
    monkeypatch.setattr(
        lifecycle_direct, "atom_lifecycle_read_mode", lambda: "filesystem"
    )
    binding = {
        "root": str(tmp_path),
        "control_root": str(control),
        "project_prefix": "AN",
        "manifest_path": manifest.name,
        "manifest_sha256": digest,
    }

    def app(name, arguments):
        return asyncio.run(
            lifecycle_direct.invoke(
                name, arguments, "db.sock", binding, "project-1"
            )
        )

    return app, control, queries


_NEW_DRAFT = {
    "header": {
        "atom_family": "SPEC",
        "container": {"component": "C00"},
        "tier": 2,
        "context": {"lens": "DES"},
    },
    "summary": "Native draft",
}


def test_direct_backend_tools_write_and_return_independent_receipts(
    tmp_path, tool_app
):
    app, _, queries = tool_app
    draft = app(lifecycle_direct.CREATE, _NEW_DRAFT)["result"]["value"]
    reference = draft["source"]["ref_id"]
    assert (tmp_path / draft["source"]["path"]).exists()
    assert draft["publication"] == {
        "state": "pending",
        "input_generation": "catalog-1",
    }
    ready = app(
        lifecycle_direct.CHANGE,
        {"atom_id": reference, "target_status": "ready"},
    )["result"]["value"]
    assert ready["source"]["saved"]["status"] == "ready"
    assert (tmp_path / ready["source"]["saved"]["path"]).exists()
    assert not (tmp_path / draft["source"]["path"]).exists()
    assert len(queries) == 2 and all(
        sql.lstrip().startswith("SELECT") for sql in queries
    )


@pytest.mark.parametrize(
    ("field", "value"),
    [
        (None, None),
        ("instance", "another-project"),
        ("manifest_sha256", "another-manifest"),
        ("operation", "change_status"),
        ("component", "C99"),
        ("channel", "RUNTIME_SCRATCH"),
    ],
)
def test_denied_project_grants_precede_catalog_and_lock(
    tmp_path, monkeypatch, tool_app, field, value
):
    app, control, queries = tool_app
    mint = lifecycle_direct._write_grant

    def grant(binding, instance, operation):
        if field is None:
            return None
        return replace(mint(binding, instance, operation), **{field: value})

    monkeypatch.setattr(lifecycle_direct, "_write_grant", grant)
    reply = app(lifecycle_direct.CREATE, _NEW_DRAFT)
    assert reply["error"]["code"] == "tool_input_invalid"
    assert "grant" in reply["error"]["message"]
    assert list(control.iterdir()) == []
    assert not (tmp_path / ".anechoic_tmp").exists()
    assert queries == []


@pytest.mark.parametrize("denied_side", ["source", "destination", "staging"])
def test_change_denial_does_not_create_staging_on_a_fresh_project(
    tmp_path, monkeypatch, tool_app, denied_side
):
    app, control, _ = tool_app
    source = control / "01_draft/AN-S-9@1-draft-DES--existing-draft.md"
    destination = control / "02_ready/AN-S-9-DES--existing-draft.md"
    staging = tmp_path / ".anechoic_tmp/atom_lifecycle"
    source.parent.mkdir()
    before = (
        "---\natom_family: SPEC\natom_id: AN-S-9\n"
        "container: {component: C00}\ncontext: {lens: DES}\n"
        "tier: 2\nstate: {status: draft, version: 1, "
        "updated_at: '2026-12-01T00:00:00+00:00'}\n"
        "---\n\n## Summary\n\nExisting draft\n"
    )
    source.write_text(before)
    mint = lifecycle_direct._write_grant
    scopes = {
        "source": (destination.parent, staging),
        "destination": (source.parent, staging),
        "staging": (control,),
    }[denied_side]

    def grant(binding, instance, operation):
        return replace(mint(binding, instance, operation), scopes=scopes)

    monkeypatch.setattr(lifecycle_direct, "_write_grant", grant)
    reply = app(
        lifecycle_direct.CHANGE,
        {"atom_id": "AN-S-9@1-draft", "target_status": "ready"},
    )
    assert reply["error"]["code"] == "tool_input_invalid"
    assert "outside its Project mount grant" in reply["error"]["message"]
    assert source.read_text() == before
    assert not destination.parent.exists()
    assert not staging.parent.exists()


def test_create_follows_grant_before_allocating_lock(
    tmp_path, tmp_path_factory, tool_app
):
    app, control, _ = tool_app
    outside = tmp_path_factory.mktemp("outside_project")
    linked = control / "01_draft"
    linked.symlink_to(outside, target_is_directory=True)
    reply = app(lifecycle_direct.CREATE, _NEW_DRAFT)
    assert reply["error"]["code"] == "tool_input_invalid"
    assert "stay inside the Project" in reply["error"]["message"]
    assert list(outside.iterdir()) == []
    assert linked.is_symlink()
    assert not (tmp_path / ".anechoic_tmp").exists()
