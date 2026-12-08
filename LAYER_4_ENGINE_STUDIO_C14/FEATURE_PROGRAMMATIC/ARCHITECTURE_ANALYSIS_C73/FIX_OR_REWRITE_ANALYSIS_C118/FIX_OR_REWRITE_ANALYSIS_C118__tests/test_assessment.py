"""Check the evidence counts and decision boundary."""

from FEATURE_PROGRAMMATIC.ARCHITECTURE_ANALYSIS_C73.FIX_OR_REWRITE_ANALYSIS_C118.assessment__shared import (
    assess,
)


def _graph():
    return {
        "nodes": [
            ["pkg", "package", "python", "db", None, None, None],
            ["mod", "module", "python", "db/db.py", "parsed", "pkg", None],
            ["test", "package", "python", "db/db__tests", None, "pkg", "Test Package"],
        ],
        "analysis_code": [
            ["Component", "C71", "db/db.py", "implementation", 25, 2],
        ],
        "code_units": [["unit", "mod", "function", "_use", 1, 0]],
        "code_unit_calls": [["caller", "unit", 2, 0]],
        "occurrences": [
            ["occ", "mod", None, "other", 1, 0, "unresolved", False],
        ],
        "test_edges": [["test", "pkg"]],
        "analysis_bindings": [["pkg", "AN-S-12@1"]],
        "read_issues": [],
    }


def _plan(minutes):
    return dict.fromkeys(("code", "callers", "state", "tests", "verification"), minutes)


def _run(graph, time, unresolved=()):
    return assess(
        graph,
        "db",
        old={"carry": "a", "update": "old", "drop": "b"},
        proposed={"carry": "a", "update": "new", "add": "c"},
        fix=_plan((5, 8)),
        rewrite=_plan(time),
        feasible={"fix": True, "rewrite": True},
        unresolved=unresolved,
    )


def test_report_counts_and_compares_same_scope():
    report = _run(_graph(), (1, 4))
    assert report["recommendation"] == "rewrite"
    assert report["estimate_minutes"] == {"fix": (25, 40), "rewrite": (5, 20)}
    assert report["obligations"] == {
        "keep": ["carry"],
        "change": ["update"],
        "add": ["add"],
        "remove": ["drop"],
    }
    assert report["metrics"]["incoming_resolved_call_sites"] == 1
    assert report["metrics"]["implementation_bytes"] == 25
    assert report["metrics"]["unresolved_import_sites"] == 1
    assert report["metrics"]["linked_test_packages"] == ["test"]
    assert report["metrics"]["spec_bindings"] == ["AN-S-12@1"]
    assert report["code_map"] == "./: _use"


def test_prefer_fix_when_ranges_overlap_or_defer_when_evidence_missing():
    assert _run(_graph(), (4, 5))["recommendation"] == "fix"
    result = _run(_graph(), (1, 4), ("Verify persisted format",))
    assert result["recommendation"] == "unresolved"
    graph = _graph()
    graph["nodes"].append(
        ["bad", "module", "python", "db/bad.py", "parse_error", "pkg", None]
    )
    result = _run(graph, (1, 4))
    assert result["recommendation"] == "unresolved"
    assert result["unresolved"] == ["Parse issue in db/bad.py"]
