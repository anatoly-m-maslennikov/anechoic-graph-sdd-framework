import io
import json
import sys
from hashlib import sha256
from pathlib import Path

import pytest
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    Source,
)

from ... import realization_graph, realization_graph_cli
from ... import stg_projection__pub as projection
from ...SOURCE_CAPTURE import SOURCE_CAPTURE__shared as capture_module
from ...SOURCE_CAPTURE.web_imports_capture import read_web_items


def request(root, previous=None, changes=None):
    return {
        "previous": previous or {},
        "changes": changes,
        "rebuild": False,
        "force_parse": False,
        "options": [None, [], []],
        "control_root": str(root),
        "structure_snapshot": None,
        "include_capture": True,
    }


def test_beta_call_sites_match_current_capture(tmp_path, monkeypatch):
    monkeypatch.delenv("ANECHOIC_C61_CAPTURE_BIN", raising=False)
    (tmp_path / "a.py").write_text(
        "import os\ndef known():\n    return 1\n\ndef run(callback):\n    known()\n    callback()\n"
    )
    current = projection._prepare(tmp_path, request(tmp_path))
    beta = realization_graph_cli._build(
        {"root": str(tmp_path), "config": {}},
        realization_graph._derive_rows,
    )
    assert beta["call_sites"] == sorted(
        current["call_sites"],
        key=lambda row: json.dumps(row, ensure_ascii=True),
    )
    assert {row[8] for row in beta["call_sites"]} == {"resolved", "unresolved"}
    nodes, occurrences, edges, tests, _ = current["facts"]
    assert sorted(nodes) == sorted(row[:6] for row in beta["nodes"])
    assert sorted(occurrences) == sorted(beta["occurrences"])
    assert sorted(edges) == sorted(beta["edges"])
    assert sorted(tests) == sorted(beta["test_edges"])


def test_graph_only_producer_does_not_start_analysis(
    tmp_path, monkeypatch, capsys
):
    (tmp_path / "a.py").write_text("def run(callback):\n    callback()\n")
    monkeypatch.setattr(sys, "argv", ["realization_graph", "--graph-only"])
    monkeypatch.setattr(
        sys,
        "stdin",
        io.StringIO(json.dumps({"root": str(tmp_path), "config": {}})),
    )

    def paused(*args, **kwargs):
        raise AssertionError("analysis must not start during graph capture")

    monkeypatch.setattr(realization_graph, "open_analysis", paused)
    monkeypatch.setattr(realization_graph_cli, "analyze_state", paused)
    assert realization_graph.main() == 0
    graph = json.loads(capsys.readouterr().out)
    assert graph["call_sites"][0][8] == "unresolved"
    assert "analysis_code" not in graph
    assert "state_effect_findings" not in graph


def test_current_deferred_capture_stages_state_without_starting_lean(
    tmp_path, monkeypatch
):
    from ... import stg_boundaries

    (tmp_path / "a.py").write_text("def run(callback):\n    callback()\n")
    monkeypatch.setattr(
        stg_boundaries,
        "analyze_state",
        lambda *args, **kwargs: pytest.fail("Lean ran during capture"),
    )
    result = projection._prepare(
        tmp_path, request(tmp_path) | {"defer_analysis": True}
    )
    assert result["boundaries"][2] is None
    assert result["call_sites"][0][8] == "unresolved"
    assert result["analysis_state"]["languages"] == {"a.py": "python"}


def test_full_incremental_move_and_offline_reuse(tmp_path, monkeypatch):
    monkeypatch.delenv("ANECHOIC_C61_CAPTURE_BIN", raising=False)
    directory = tmp_path / "old"
    directory.mkdir()
    (directory / "one.py").write_bytes(b"import os\n")
    first = projection._prepare(tmp_path, request(tmp_path))
    row = first["capture"]["sources"]["old/one.py"]
    assert row["sha256"] == sha256(b"import os\n").hexdigest()
    assert first["capture"]["coverage"]["complete"] == ["."]
    previous = {
        path: row["source"]
        for path, row in first["capture"]["sources"].items()
    }
    (directory / "one.py").write_bytes(b"import pathlib\n")
    directory.rename(tmp_path / "new")
    incremental = projection._prepare(
        tmp_path,
        request(tmp_path, previous, [{"old_path": "old", "new_path": "new"}]),
    )
    fresh = projection._prepare(tmp_path, request(tmp_path))
    assert incremental["facts"] == fresh["facts"]
    assert incremental["capture"]["sources"] == fresh["capture"]["sources"]
    assert incremental["capture"]["actions"]["removed"] == ["old/one.py"]
    assert incremental["capture"]["coverage"]["complete"] == ["new", "old"]
    previous = {
        path: row["source"]
        for path, row in fresh["capture"]["sources"].items()
    }
    restart = projection._prepare(tmp_path, request(tmp_path, previous))
    assert restart["capture"]["actions"]["reused"] == ["new/one.py"]
    assert restart["capture"]["sources"]["new/one.py"]["sha256"] is None
    assert not restart["capture"]["hashes_complete"]
    replay = request(tmp_path, previous)
    replay["previous_hashes"] = {
        "new/one.py": {
            "signature": previous["new/one.py"]["signature"],
            "sha256": fresh["capture"]["sources"]["new/one.py"]["sha256"],
        }
    }
    replayed = projection._prepare(tmp_path, replay)
    assert replayed["capture"]["sources"] == fresh["capture"]["sources"]
    assert replayed["capture"]["hashes_complete"]


def test_incomplete_discovery_never_claims_removal(tmp_path, monkeypatch):
    (tmp_path / "a.py").write_text("import os\n")
    previous = projection._prepare(tmp_path, request(tmp_path))["changed"]

    def denied(*args, **kwargs):
        raise PermissionError(13, "denied", str(tmp_path / "private"))

    monkeypatch.setattr(capture_module, "_discover", denied)
    with pytest.raises(projection.CaptureFailure) as caught:
        projection._prepare(tmp_path, request(tmp_path, previous))
    evidence = caught.value.capture
    assert evidence["actions"]["removed"] == []
    assert evidence["coverage"] == {"complete": [], "incomplete": ["private"]}
    assert evidence["failures"][0]["stage"] == "discovery"


def test_web_hash_is_from_scanner_bytes_and_preserves_newlines(tmp_path):
    raw = b"import './a';\r\nconst a = 1;\r"
    (tmp_path / "entry.js").write_bytes(raw)
    hashes = {}
    items = read_web_items(
        tmp_path,
        {"entry.js": Source("javascript", "unsupported", "s")},
        {"javascript"},
        Source,
        hashes=hashes,
    )
    assert hashes["entry.js"] == sha256(raw).hexdigest()
    assert items[0]["text"] == "import './a';\nconst a = 1;\n"


def test_gitignore_widens_and_binary_is_a_parse_failure(tmp_path, monkeypatch):
    monkeypatch.delenv("ANECHOIC_C61_CAPTURE_BIN", raising=False)
    (tmp_path / "binary.py").write_bytes(b"\x00\xff")
    first = projection._prepare(tmp_path, request(tmp_path))
    failure = first["capture"]["failures"][0]
    assert (failure["path"], failure["stage"], failure["code"]) == (
        "binary.py",
        "parse",
        "parse_error",
    )
    assert (
        first["capture"]["sources"]["binary.py"]["sha256"]
        == sha256(b"\x00\xff").hexdigest()
    )
    previous = first["changed"]
    (tmp_path / ".gitignore").write_text("binary.py\n")
    updated = projection._prepare(
        tmp_path, request(tmp_path, previous, [{"new_path": ".gitignore"}])
    )
    assert updated["capture"]["mode"] == "full"
    assert updated["capture"]["coverage"]["complete"] == ["."]


def test_failed_read_and_drift_are_explicit(tmp_path, monkeypatch):
    monkeypatch.delenv("ANECHOIC_C61_CAPTURE_BIN", raising=False)
    path = tmp_path / "a.py"
    path.write_text("import os\n")
    read = Path.read_bytes

    def deny(target):
        if target == path:
            raise PermissionError("fixture denied")
        return read(target)

    with monkeypatch.context() as fixture:
        fixture.setattr(Path, "read_bytes", deny)
        result = projection._prepare(tmp_path, request(tmp_path))
    evidence = result["capture"]
    assert evidence["coverage"]["incomplete"] == ["a.py"]
    assert evidence["failures"][0]["stage"] == "read"
    assert evidence["sources"]["a.py"]["sha256"] is None

    def change(*args, **kwargs):
        path.write_text("import pathlib\n")
        return [], [], [], []

    monkeypatch.setattr(projection, "prepare_boundaries", change)
    with pytest.raises(projection.CaptureFailure) as caught:
        projection._prepare(tmp_path, request(tmp_path))
    assert caught.value.capture["failures"][-1]["code"] == "input_drift"
    assert caught.value.capture["coverage"]["complete"] == []
    assert caught.value.capture["actions"]["removed"] == []


def test_invalid_binding_has_no_pins_and_typed_failure(tmp_path):
    package = tmp_path / "pkg"
    package.mkdir()
    (package / "__init__.py").write_text("")
    (package / "pkg__spec_bind.yaml").write_text("implements: wrong\n")
    result = projection._prepare(tmp_path, request(tmp_path))
    failures = result["capture"]["failures"]
    assert any(
        row["path"] == "pkg/pkg__spec_bind.yaml"
        and row["code"] == "invalid_spec_bind"
        for row in failures
    )
    assert result["trace"][0] == []
    assert result["trace"][1]["pkg"] == "invalid"
    sidecar = result["capture"]["bindings"]["pkg/pkg__spec_bind.yaml"]
    assert sidecar["sha256"] == sha256(b"implements: wrong\n").hexdigest()
    assert sidecar["owner"] == "pkg" and sidecar["pins"] == []
    traced = projection._trace_capture(
        tmp_path, [("pkg", "package", None, "pkg", None, None)]
    )
    assert traced["bindings"] == result["capture"]["bindings"]
    assert traced["failures"] == failures
    assert set(traced["examined"]) == {
        "pkg/pkg__spec_bind.yaml",
        "pkg/pkg.p.spec_trace.md",
    }


def test_add_edit_rename_directory_move_delete_match_full(
    tmp_path, monkeypatch
):
    monkeypatch.delenv("ANECHOIC_C61_CAPTURE_BIN", raising=False)
    (tmp_path / "a.py").write_text("import missing\nimport missing\n")
    current = projection._prepare(tmp_path, request(tmp_path))

    def compare(changes):
        nonlocal current
        rows = current["capture"]["sources"]
        previous = {path: row["source"] for path, row in rows.items()}
        next_request = request(tmp_path, previous, changes)
        next_request["previous_hashes"] = {
            path: {
                "signature": row["source"]["signature"],
                "sha256": row["sha256"],
            }
            for path, row in rows.items()
            if row["sha256"] is not None
        }
        current = projection._prepare(tmp_path, next_request)
        full = projection._prepare(tmp_path, request(tmp_path))
        assert current["facts"] == full["facts"]
        assert current["call_sites"] == full["call_sites"]
        assert current["trace"] == full["trace"]
        assert current["capture"]["sources"] == full["capture"]["sources"]
        assert current["capture"]["failures"] == full["capture"]["failures"]

    (tmp_path / "b.py").write_text("import a\n")
    compare([{"new_path": "b.py"}])
    (tmp_path / "a.py").write_text(
        "import missing\nimport missing\nimport os\n"
    )
    compare([{"new_path": "a.py"}])
    (tmp_path / "b.py").rename(tmp_path / "c.py")
    compare([{"old_path": "b.py", "new_path": "c.py"}])
    folder = tmp_path / "folder"
    folder.mkdir()
    (tmp_path / "c.py").rename(folder / "c.py")
    compare([{"old_path": "c.py", "new_path": "folder"}])
    folder.rename(tmp_path / "moved")
    compare([{"old_path": "folder", "new_path": "moved"}])
    (tmp_path / "moved" / "c.py").unlink()
    compare([{"old_path": "moved/c.py"}])


def test_retries_read_error_before_noop(tmp_path, monkeypatch):
    monkeypatch.delenv("ANECHOIC_C61_CAPTURE_BIN", raising=False)
    path = tmp_path / "a.py"
    path.write_text("import os\n")
    real_read = Path.read_bytes
    with monkeypatch.context() as fixture:

        def deny(target):
            if target == path:
                raise PermissionError("fixture denied")
            return real_read(target)

        fixture.setattr(Path, "read_bytes", deny)
        first = projection._prepare(tmp_path, request(tmp_path))
    previous = first["changed"]
    result = projection._prepare(
        tmp_path, request(tmp_path, previous, [{"new_path": "notes.txt"}])
    )
    assert result["capture"]["sources"]["a.py"]["source"]["status"] == "parsed"
    assert "a.py" in result["capture"]["coverage"]["complete"]


def test_web_scanner_hash_covers_original_bytes(tmp_path):
    path = tmp_path / "entry.js"
    data = b"import './missing.js';\r\n"
    path.write_bytes(data)
    result = projection._prepare(tmp_path, request(tmp_path))
    source = result["capture"]["sources"]["entry.js"]
    assert source["source"]["status"] == "parsed"
    assert source["sha256"] == sha256(data).hexdigest()
    assert any("unresolved" in str(row) for row in result["facts"][1])


def test_rust_stage_hash_is_carried_only_from_stable_new_stage(tmp_path):
    import duckdb

    from ...rust_source_capture import _read_stage

    source = tmp_path / "a.py"
    source.write_bytes(b"import os\n")
    signature = capture_module._stat_signature(source)
    pending = {"a.py": (source, signature, "python")}
    digest = sha256(b"import os\n").hexdigest()
    connection = duckdb.connect(":memory:")
    connection.execute(
        "CREATE TABLE sources(path VARCHAR, status VARCHAR, sha256 VARCHAR)"
    )
    connection.execute(
        "CREATE TABLE sites(path VARCHAR, module VARCHAR, name VARCHAR, level BIGINT, line BIGINT, col BIGINT, image BOOLEAN, ordinal BIGINT)"
    )
    connection.execute(
        "CREATE TABLE forwarded(path VARCHAR, bound VARCHAR, name VARCHAR, line BIGINT, col BIGINT, ordinal BIGINT)"
    )
    connection.execute(
        "INSERT INTO sources VALUES ('a.py', 'parsed', ?)", [digest]
    )
    hashes = {}
    result = _read_stage(
        connection, pending, capture_module._stat_signature, hashes
    )
    assert result["a.py"].status == "parsed"
    assert hashes == {"a.py": digest}
    source.write_text("import pathlib\n")
    hashes = {}
    assert (
        _read_stage(
            connection, pending, capture_module._stat_signature, hashes
        )
        == {}
    )
    assert hashes == {}
    connection.execute("ALTER TABLE sources DROP COLUMN sha256")
    pending["a.py"] = (
        source,
        capture_module._stat_signature(source),
        "python",
    )
    assert (
        _read_stage(
            connection, pending, capture_module._stat_signature, hashes
        )["a.py"].status
        == "parsed"
    )
    assert hashes == {}
    connection.close()
