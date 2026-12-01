import asyncio
import json
from hashlib import sha256
from pathlib import Path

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


def test_direct_backend_tools_write_and_return_independent_receipts(
    tmp_path, monkeypatch
):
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

    draft = app(
        lifecycle_direct.CREATE,
        {
            "header": {
                "atom_family": "SPEC",
                "container": {"component": "C00"},
                "tier": 2,
                "context": {"lens": "DES"},
            },
            "summary": "Native draft",
        },
    )["result"]["value"]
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
