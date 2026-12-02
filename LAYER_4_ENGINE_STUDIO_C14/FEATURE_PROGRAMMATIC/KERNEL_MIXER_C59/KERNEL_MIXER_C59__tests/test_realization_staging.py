"""Check staged source evidence and committed visibility independently of public graph rows."""

from hashlib import sha256
from pathlib import Path
from uuid import uuid4
from types import SimpleNamespace
from unittest.mock import Mock

import duckdb
import pytest
from pydantic import BaseModel

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_services.realization_audit import (
    realization_projection,
    realization_staging,
)
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    ImportSite,
    Source,
    SOURCE_RECORDS,
)


class _Selection(BaseModel):
    root: Path
    control_root: Path
    structure_snapshot: Path | None = None


_SOURCE = Source(
    "python",
    "parsed",
    "stat:sample",
    (
        ImportSite("library", None, 0, 1, 0, True),
        ImportSite("library", "item", 0, 2, 3, False, True),
    ),
    None,
    (("library", "other", 4, 0),),
    (("item", 5, 1),),
)
_DIGEST = sha256(b"input bytes").hexdigest()


def _capture(
    sources, *, complete=(".",), incomplete=(), removed=(), failures=()
):
    return {
        "mode": "full" if complete == (".",) else "addressed",
        "coverage": {
            "complete": list(complete),
            "incomplete": list(incomplete),
        },
        "actions": {"replaced": [], "reused": [], "removed": list(removed)},
        "sources": {
            path: {"source": source, "sha256": _DIGEST}
            for path, source in SOURCE_RECORDS.dump_python(
                sources, mode="json"
            ).items()
        },
        "failures": failures,
    }


def _publish(db, evidence):
    previous = realization_staging.sources(db) or {}
    sources, digests = realization_staging.unpack(previous, evidence)
    generation = uuid4()
    realization_staging.publish(
        db,
        (generation, "instance", "manifest", "model"),
        sources,
        digests,
        evidence,
    )
    return generation


def test_analysis_is_fenced_by_current_graph_and_catalog():
    with duckdb.connect() as db:
        _publish(db, _capture({"a.py": _SOURCE}))
        db.execute("CREATE SCHEMA ontology")
        db.execute(
            "CREATE TABLE ontology.applicable_model (instance_id VARCHAR, id VARCHAR, model_sha256 VARCHAR, manifest_sha256 VARCHAR, structure VARCHAR)"
        )
        db.execute(
            "INSERT INTO ontology.applicable_model VALUES ('instance', 'catalog', 'model', 'manifest', '{}')"
        )
        db.execute(
            "CREATE TABLE ops.source_generations (scope VARCHAR, generation UUID, manifest_sha256 VARCHAR, model_sha256 VARCHAR)"
        )
        db.execute(
            "INSERT INTO ops.source_generations VALUES ('atoms', ?, 'manifest', 'model')",
            [str(uuid4())],
        )
        db.execute(
            "CREATE TABLE ops.realization_graph_revision (revision VARCHAR, structure_sha256 VARCHAR)"
        )
        db.execute(
            "INSERT INTO ops.realization_graph_revision VALUES (?, ?)",
            ["graph-1", sha256(b"{}").hexdigest()],
        )
        db.execute("CREATE TABLE import_nodes (node_key VARCHAR)")
        db.execute("INSERT INTO import_nodes VALUES ('node-1')")
        basis = realization_projection.analysis_basis(db)
        assert db.execute("SELECT * FROM import_nodes").fetchall() == [
            ("node-1",)
        ]
        db.execute(
            "UPDATE ops.realization_graph_revision SET revision = 'graph-2'"
        )
        db.execute("INSERT INTO import_nodes VALUES ('node-2')")
        metrics = [("C1", 1, 1, 1, 1, 1, 1, 1, 1, 1)]
        with pytest.raises(ValueError, match="basis changed"):
            realization_projection.publish_analysis(db, basis, metrics)
        assert db.execute(
            "SELECT * FROM import_nodes ORDER BY 1"
        ).fetchall() == [("node-1",), ("node-2",)]
        current = realization_projection.analysis_basis(db)
        realization_projection.publish_analysis(db, current, metrics)
        assert db.execute(
            "SELECT count(*) FROM component_metrics"
        ).fetchone() == (5,)
        db.execute(
            "UPDATE ops.source_generations SET generation = ?", [str(uuid4())]
        )
        with pytest.raises(ValueError, match="basis changed"):
            realization_projection.publish_analysis(db, current, [])
        current = realization_projection.analysis_basis(db)
        db.execute("UPDATE ontology.applicable_model SET id = 'new-catalog'")
        with pytest.raises(ValueError, match="basis changed"):
            realization_projection.publish_analysis(db, current, [])
        db.execute(
            "UPDATE ontology.applicable_model SET structure = '{\"new\":1}'"
        )
        with pytest.raises(ValueError, match="basis is unavailable"):
            realization_projection.analysis_basis(db)
        assert db.execute("SELECT count(*) FROM import_nodes").fetchone() == (
            2,
        )


def test_graph_publication_changes_revision_in_same_transaction(
    tmp_path, monkeypatch
):
    snapshot = tmp_path / "structure.json"
    snapshot.write_text("{}")
    for name in (
        "replace_import_sources",
        "replace_imports",
        "replace_native_traces",
    ):
        monkeypatch.setattr(realization_projection, name, Mock())
    monkeypatch.setattr(
        realization_projection.boundary_tables, "replace_boundaries", Mock()
    )
    with duckdb.connect() as db:
        store = SimpleNamespace(
            _connection=db, mark_graph_registration_changed=Mock()
        )
        selection = SimpleNamespace(structure_snapshot=snapshot)
        prepared = (
            {},
            {},
            ([], [], [], [], []),
            ([], {}),
            ([], [], []),
            [],
            None,
            (None, {}, None),
        )
        db.begin()
        realization_projection.publish(
            store, None, prepared, selection=selection, model_pin=None
        )
        first = db.execute(
            "SELECT revision, structure_sha256 FROM ops.realization_graph_revision"
        ).fetchone()
        db.commit()
        db.begin()
        realization_projection.publish(
            store, None, prepared, selection=selection, model_pin=None
        )
        assert (
            db.execute(
                "SELECT revision FROM ops.realization_graph_revision"
            ).fetchone()[0]
            != first[0]
        )
        db.rollback()
        assert (
            db.execute(
                "SELECT revision, structure_sha256 FROM ops.realization_graph_revision"
            ).fetchone()
            == first
        )
        assert first[1] == sha256(b"{}").hexdigest()


def test_graph_rejects_structure_changed_after_capture(tmp_path):
    snapshot = tmp_path / "structure.json"
    snapshot.write_text('{"changed":true}')
    evidence = {
        "analysis_state": {},
        "structure_sha256": sha256(b"{}").hexdigest(),
    }
    prepared = (None, None, None, None, None, None, None, (None, {}, evidence))
    with duckdb.connect() as db:
        store = SimpleNamespace(_connection=db)
        with pytest.raises(
            ValueError, match="Structure changed after capture"
        ):
            realization_projection.publish(
                store,
                None,
                prepared,
                selection=SimpleNamespace(structure_snapshot=snapshot),
                model_pin=None,
            )
        assert not db.execute(
            "SELECT 1 FROM information_schema.tables WHERE table_name = 'realization_graph_revision'"
        ).fetchone()


def test_typed_staging_retains_rows_and_issues_across_failed_admission(
    tmp_path,
):
    path = tmp_path / "evidence.duckdb"
    source = {"project/plant.py": _SOURCE}
    with duckdb.connect(str(path)) as db, db.cursor() as reader:
        db.begin()
        original = _publish(db, _capture(source))
        db.commit()
        assert realization_staging.sources(reader) == source
        assert realization_staging.hashes(reader) == {
            "project/plant.py": {
                "signature": _SOURCE.signature,
                "sha256": _DIGEST,
            }
        }
        assert reader.execute(
            'SELECT imports[2]."column", imports[2].previous_image '
            "FROM stg.realization_files"
        ).fetchone() == (3, True)

        db.begin()
        _publish(db, _capture({}, removed=source))
        assert realization_staging.sources(reader) == source
        db.rollback()
        assert reader.execute(
            "SELECT generation FROM ops.realization_source_generation"
        ).fetchone() == (original,)

        failure = {
            "path": "project",
            "stage": "discovery",
            "code": "discovery_error",
            "diagnostic": "unreadable",
        }
        realization_staging.record_failure(db, {"failures": [failure]})
        assert reader.execute(
            "SELECT relative_path, stage, code, attempted FROM ops.ingestion_issues_realization"
        ).fetchall() == [("project", "discovery", "discovery_error", True)]

        incomplete = _capture({}, incomplete=("project",))
        with pytest.raises(ValueError, match="establish source absence"):
            realization_staging.unpack(source, incomplete)
        assert realization_staging.sources(reader) == source

        db.begin()
        _publish(db, _capture({}, removed=source))
        db.commit()
        assert realization_staging.sources(reader) == {}
        assert not reader.execute(
            "SELECT * FROM ops.ingestion_issues_realization"
        ).fetchall()


def test_legacy_cache_without_hashes_requests_reparse_but_proven_cache_reuses():
    selection = _Selection(
        root=Path("/project"),
        control_root=Path("/project/control"),
        structure_snapshot=None,
    )
    previous = {"a.py": _SOURCE}
    proven = {"a.py": {"signature": _SOURCE.signature, "sha256": _DIGEST}}
    initial = realization_projection.graph_command(
        selection, {}, lambda: previous, dict
    )
    assert initial["force_parse"]
    cached = realization_projection.graph_command(
        selection, {}, lambda: previous, lambda: proven
    )
    assert not cached["force_parse"]
    assert cached["previous_hashes"] == proven
    assert (
        realization_projection.prepared_graph(
            previous, {"capture": {"mode": "noop"}}
        )
        is None
    )


def test_scope_recovers_only_rechecked_or_removed_realization_inputs():
    fixed, moved, hidden = (
        "src/fixed.py",
        "src/moved.py",
        "src/hidden/input.py",
    )
    previous = dict.fromkeys((fixed, moved, hidden), _SOURCE)
    failures = [
        {
            "path": path,
            "stage": "read",
            "code": "read_error",
            "diagnostic": "not readable",
        }
        for path in previous
    ]
    with duckdb.connect() as db, duckdb.connect() as other:
        _publish(db, _capture(previous))
        other_generation = _publish(other, _capture({hidden: _SOURCE}))
        for _ in range(2):
            realization_staging.record_failure(db, {"failures": failures})
        issue_paths = "SELECT relative_path FROM ops.ingestion_issues_realization ORDER BY 1"
        assert db.execute(issue_paths).fetchall() == [
            (p,) for p in sorted(previous)
        ]
        renamed = "src/renamed.py"
        _publish(
            db,
            _capture(
                {fixed: _SOURCE, renamed: _SOURCE, hidden: _SOURCE},
                incomplete=("src/hidden",),
                removed=(moved,),
            ),
        )
        assert db.execute(issue_paths).fetchall() == [(hidden,)]
        assert moved not in realization_staging.sources(db)
        assert hidden in realization_staging.sources(db)
        _publish(db, _capture({fixed: _SOURCE, renamed: _SOURCE}))
        assert db.execute(issue_paths).fetchall() == []
        assert hidden not in realization_staging.sources(db)
        assert realization_staging.sources(other) == {hidden: _SOURCE}
        assert other.execute(issue_paths).fetchall() == []
        assert other.execute(
            "SELECT generation FROM ops.realization_source_generation"
        ).fetchone() == (other_generation,)
