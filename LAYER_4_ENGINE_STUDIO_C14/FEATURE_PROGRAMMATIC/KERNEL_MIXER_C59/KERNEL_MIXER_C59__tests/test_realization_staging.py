"""Check staged source evidence and committed visibility independently of public graph rows."""

from hashlib import sha256
from pathlib import Path
from uuid import uuid4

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
