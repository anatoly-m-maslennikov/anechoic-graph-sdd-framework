"""AN-T-4184 acceptance with two local Project databases and real captures."""

import json
import os
from contextlib import ExitStack, closing
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

import pytest
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    NativeProjectSelection,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_process_client__pub import (
    capture_project,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61 import (
    stg_projection__pub as graph_capture,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.SOURCE_CAPTURE import (
    SOURCE_CAPTURE__shared as source_capture,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    RebuildPublication,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59 import realization_projection
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.query_services.native_query_runtime import (
    NativeQueryInputs,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.native_service_owner import (
    NativeQueryOwner,
)


def _write_inputs(selection, relation_types):
    fingerprint = sha256(repr(sorted(relation_types)).encode()).hexdigest()
    directory = selection.root / f".model-{fingerprint[:8]}"
    directory.mkdir(exist_ok=True)
    raw = json.dumps(
        {
            "model_sha256": fingerprint,
            "relation_types": sorted(relation_types),
            "module_sources": {},
        }
    ).encode()
    (directory / "model.json").write_bytes(raw)
    selection.structure_snapshot.write_text(
        json.dumps(
            {
                "model_sha256": fingerprint,
                "project": {
                    "ref": selection.manifest_ref,
                    "sha256": selection.manifest_sha256,
                },
                "components": {},
            }
        )
    )
    return str(directory), fingerprint, sha256(raw).hexdigest()


def _graph(runtime, store, changes=None):
    selection = runtime.selection
    command = realization_projection.graph_command(
        selection,
        runtime._inputs.realization_options,
        lambda: realization_projection.source_basis(store),
        lambda: realization_projection.hash_basis(store),
        changes=changes,
    )
    try:
        return {"result": graph_capture._prepare(selection.root, command)}
    except graph_capture.CaptureFailure as error:
        return {"error": str(error), "capture": error.capture}


def _project(root, stack, *, admit_reference, storage="disk"):
    control = root / "_anechoic_test"
    control.mkdir(parents=True)
    manifest = control / "AN-S-1-PROJECT_MANIFEST--manifest.md"
    manifest.write_text(
        "---\natom_family: SPEC\natom_id: AN-S-1\n"
        "container: {component: C00}\ntier: -1\n"
        "context: {template: project_manifest, lens: SPEC}\n"
        "state: {status: active, version: 1, updated_at: '2026-11-19T00:00:00Z'}\n"
        "---\n\n## Summary\n\nExample\n\n"
        "## Claim\n\n### Formal Claim\n\n```python\n"
        "from anechoic.formal_claims import declare_entity\n"
        "from anechoic.model import ProjectManifest\n"
        "declare_entity(entity_name='Project Manifest', "
        "instance=ProjectManifest(name='Example', prefix='AN'))\n```\n"
    )
    (control / "AN-S-2--relation.md").write_text(
        "---\nidentity: {atom_id: AN-S-2}\n"
        "context: {container: {component: C00}}\n"
        "state: {status: active, version: 1}\n"
        "relations: {REFERENCES: [AN-S-1]}\n---\n\n## Summary\n\nLink\n"
    )
    (root / "pkg").mkdir()
    (root / "pkg/__init__.py").write_text("")
    (root / "pkg/seed.py").write_text("import os\n")
    selection = NativeProjectSelection(
        root=root,
        control_root=control,
        control_relative=control.relative_to(root),
        instance_id=sha256(str(root).encode()).hexdigest(),
        project_name="Example",
        project_prefix="AN",
        manifest_path=manifest,
        manifest_ref="AN-S-1@1",
        manifest_sha256=sha256(manifest.read_bytes()).hexdigest(),
        structure_snapshot=root / ".structure.json",
        parameters={
            "runtime": {
                "iwe_console": {"storage": storage},
                "journal": {"storage": "duckdb"},
            }
        },
    )
    types = frozenset({"CONTAINED_BY", "CONTAINS"})
    if admit_reference:
        types |= {"REFERENCES"}
    inputs = NativeQueryInputs(
        validate_manifest=None,
        relation_types=types,
        inverses={"CONTAINED_BY": "CONTAINS"},
        extension_directory=Path(
            os.environ.get(
                "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY",
                ".anechoic_tmp/workbench/extensions",
            )
        ).resolve(),
        model_generation=_write_inputs(selection, types),
        realization_options=(None, (), {}),
    )
    runtime = NativeQueryOwner(selection, inputs)
    stack.callback(runtime.close)

    def graph_input(store):
        return realization_projection.prepared_graph(
            realization_projection.source_basis(store),
            _graph(runtime, store)["result"],
        )

    runtime.start(
        local_watcher=False,
        capture=capture_project(selection),
        graph_input=graph_input,
    )
    return runtime


def _rows(db, sql):
    return db.execute(sql).fetchall()


def _model(runtime):
    db = runtime._owner()._connection
    return json.loads(
        _rows(db, "SELECT model FROM int_lifecycle_generation")[0][0]
    )


def _reference_edges(db):
    return _rows(
        db,
        "SELECT source_ref, target_ref FROM mrt.atom_graph_relations "
        "WHERE relation_type = 'REFERENCES' ORDER BY ALL",
    )


def _issues(db, subject):
    return _rows(
        db,
        f"SELECT relative_path, stage, code FROM ops.ingestion_issues_{subject} ORDER BY ALL",
    )


def _admitted(db):
    return tuple(
        _rows(db, sql)
        for sql in (
            "SELECT scope, generation, model_sha256 FROM ops.source_generations ORDER BY scope",
            "SELECT generation, model_sha256 FROM ops.realization_source_generation",
            "SELECT reference, filename FROM main.atoms ORDER BY ALL",
            "SELECT source_ref, relation_type, target_ref FROM main.relations ORDER BY ALL",
            "SELECT node_key, relative_path FROM main.import_nodes ORDER BY ALL",
            "SELECT * FROM main.package_audit ORDER BY ALL",
            "SELECT * FROM ontology.applicable_model ORDER BY ALL",
            "SELECT * FROM mrt.project_structure ORDER BY ALL",
            "SELECT * FROM mrt.realization_edges ORDER BY ALL",
            "SELECT * FROM mrt.packages ORDER BY ALL",
            "SELECT * FROM mrt.issues_realization ORDER BY ALL",
            "SELECT * FROM mrt.issues_packages ORDER BY ALL",
        )
    )


def _rebuild(runtime, *, changes=None):
    store = runtime._owner()
    return runtime.publish_rebuild(
        RebuildPublication(
            instance_id=runtime.selection.instance_id,
            model_pin=runtime._inputs.model_generation,
            atom_epoch=runtime._capture_epoch,
            graph_epoch=runtime._realization_epoch,
            target="all",
            selection=None,
            has_graph=True,
            has_capture=True,
        ),
        _graph(runtime, store, changes),
        capture_project(runtime.selection),
        generation=uuid4(),
    )


@pytest.fixture
def projects(tmp_path, monkeypatch):
    monkeypatch.delenv("ANECHOIC_C61_CAPTURE_BIN", raising=False)
    with ExitStack() as stack:
        yield (
            _project(tmp_path / "a", stack, admit_reference=False),
            _project(tmp_path / "b", stack, admit_reference=True),
        )


def test_project_isolation_and_edge_admission(projects):
    a, b = projects
    with (
        closing(a._owner()._connection.cursor()) as left,
        closing(b._owner()._connection.cursor()) as right,
    ):
        assert _model(a) != _model(b)
        for db in (left, right):
            assert _rows(
                db, "SELECT reference FROM main.atoms ORDER BY reference"
            ) == [
                ("AN-S-1",),
                ("AN-S-2",),
            ]
        assert _reference_edges(left) == []
        assert _reference_edges(right) == [("AN-S-2", "AN-S-1")]
        assert _issues(left, "atoms") == [
            (
                "_anechoic_test/AN-S-2--relation.md",
                "validation",
                "undeclared_relation",
            ),
        ]
        assert _issues(right, "atoms") == []


def test_failed_capture_retry_move_remove_and_recovery(projects, monkeypatch):
    a, b = projects
    root = a.selection.root
    source = root / "pkg/bad.py"
    source.write_bytes(b"\x00\xff")
    _rebuild(a)
    parse_issue = ("pkg/bad.py", "parse", "parse_error")
    with (
        closing(a._owner()._connection.cursor()) as left,
        closing(b._owner()._connection.cursor()) as right,
    ):
        before = _admitted(left), _model(a)
        other = (
            _admitted(right),
            _model(b),
            _issues(right, "atoms"),
            _issues(right, "realization"),
        )
        assert _issues(left, "realization") == [parse_issue]

        diagnostic = "denied"

        def unreadable(*args, **kwargs):
            raise PermissionError(13, diagnostic, str(source.parent))

        (root / "pkg/new.py").write_text("import pathlib\n")
        issue = ("pkg", "discovery", "discovery_error")
        with monkeypatch.context() as deny:
            deny.setattr(source_capture, "_discover", unreadable)
            for _ in range(2):
                with pytest.raises(ValueError, match="denied"):
                    _rebuild(a)
                assert (_admitted(left), _model(a)) == before
                assert _issues(left, "realization") == [issue, parse_issue]
                assert (
                    _admitted(right),
                    _model(b),
                    _issues(right, "atoms"),
                    _issues(right, "realization"),
                ) == other
            diagnostic = "still unreadable"
            with pytest.raises(ValueError, match=diagnostic):
                _rebuild(a)
            assert _issues(left, "realization") == [issue, parse_issue]
            assert (
                "still unreadable"
                in _rows(
                    left,
                    "SELECT diagnostic FROM ops.ingestion_issues_realization "
                    "WHERE code = 'discovery_error'",
                )[0][0]
            )

        moved = root / "pkg/moved.py"
        source.rename(moved)
        _rebuild(
            a, changes=[{"old_path": "pkg/bad.py", "new_path": "pkg/moved.py"}]
        )
        assert _issues(left, "realization") == [
            issue,
            ("pkg/moved.py", "parse", "parse_error"),
        ]
        moved.unlink()
        _rebuild(a, changes=[{"old_path": "pkg/moved.py", "new_path": None}])
        assert _issues(left, "realization") == [issue]
        _rebuild(a)
        assert _issues(left, "realization") == []
        moved.write_bytes(b"\x00\xff")
        _rebuild(a)
        assert _issues(left, "realization") == [
            ("pkg/moved.py", "parse", "parse_error")
        ]
        moved.write_text("import pathlib\n")
        _rebuild(a)
        assert _issues(left, "realization") == []
        assert (
            _admitted(right),
            _model(b),
            _issues(right, "atoms"),
            _issues(right, "realization"),
        ) == other


def test_candidate_model_commit_and_runtime_rollback(projects, monkeypatch):
    a, _ = projects
    db = a._owner()._connection
    original = a._stage_atom_capture
    old_model = _model(a)
    types = a._inputs.relation_types | {"REFERENCES"}
    candidate = _write_inputs(a.selection, types)
    a._inputs = replace(
        a._inputs, model_generation=candidate, relation_types=types
    )
    before = _admitted(db)
    with closing(db.cursor()) as reader:

        def fail_after_stage(*args, **kwargs):
            original(*args, **kwargs)
            assert _model(a)["model_sha256"] == candidate[1]
            assert _reference_edges(db) == [("AN-S-2", "AN-S-1")]
            assert _admitted(reader) == before
            raise RuntimeError("after staging candidate")

        with monkeypatch.context() as fault:
            fault.setattr(a, "_stage_atom_capture", fail_after_stage)
            with pytest.raises(RuntimeError, match="after staging candidate"):
                _rebuild(a)
        assert _admitted(reader) == before
        assert _model(a) == old_model
        diagnostics = _rows(db, "SELECT code FROM ops.runtime_diagnostics")
        _rebuild(a)
        assert _reference_edges(reader) == [("AN-S-2", "AN-S-1")]
        assert _issues(reader, "atoms") == []
        assert (_model(a)["model_sha256"], diagnostics) == (
            candidate[1],
            [("RuntimeError",)],
        )
        assert _rows(db, "SELECT code FROM ops.runtime_diagnostics") == []


def test_successful_incomplete_scan_retains_uninspected_issue(
    projects, monkeypatch
):
    a, b = projects
    root = a.selection.root
    source = root / "pkg/bad.py"
    source.write_bytes(b"\x00\xff")
    _rebuild(a)
    before = _issues(b._owner()._connection, "realization")
    source.write_text("import pathlib\n")
    read_bytes = Path.read_bytes

    def read(self):
        if self == source:
            raise PermissionError(13, "denied", str(self))
        return read_bytes(self)

    with monkeypatch.context() as deny:
        deny.setattr(Path, "read_bytes", read)
        _rebuild(a)
    db = a._owner()._connection
    assert _rows(
        db, "SELECT incomplete FROM ops.realization_source_generation"
    ) == [
        (["pkg/bad.py"],),
    ]
    assert _issues(db, "realization") == [
        ("pkg/bad.py", "parse", "parse_error"),
        ("pkg/bad.py", "read", "read_error"),
    ]
    _rebuild(a)
    assert _issues(db, "realization") == []
    assert _issues(b._owner()._connection, "realization") == before
