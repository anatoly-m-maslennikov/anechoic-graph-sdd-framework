"""Check call evidence and the admitted endpoint identities."""

from unittest.mock import NonCallableMock

import pytest

from ...call_graph import project_call_sites
from ...realization_graph import _web_code_units
from ... import stg_projection__pub as projection


def _component(identity, path, io, *, parent=None, process=None):
    return {
        "id": identity,
        "kind": "component",
        "path": path,
        "parent": parent,
        "fields": {"boundaries": {"io": io, "process": process or {}}},
    }


def _ownership(*components):
    def owner(path):
        return next(
            (
                item
                for item in components
                if path.startswith(item["path"] + "/")
            ),
            None,
        )

    return NonCallableMock(
        spec_set=["entries", "owner"],
        entries={item["id"]: item for item in components},
        owner=owner,
    )


def test_model_bound_calls_keep_dynamic_and_ambiguous_sites():
    callers = _component("C1", "client", {}, process={"runtime": True})
    provider = _component(
        "C2",
        "server",
        {
            "server": {
                "direct": {"transport": "in_process", "entry": "api.read"},
                "command": {"transport": "cli", "module": "server.cli"},
                "query": {
                    "transport": "http",
                    "routes": {"query": "GET /query"},
                },
                "events": {
                    "transport": "json_lines",
                    "module": "server.events",
                },
            }
        },
        process={"runtime": True},
    )
    duplicate = _component(
        "C3",
        "shadow",
        {"server": {"command": {"transport": "cli", "module": "server.cli"}}},
        process={"runtime": True},
    )
    source = {
        "client/main.py": (
            "import httpx as http\n"
            "import subprocess as sp\n"
            "from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import JsonLineClient as peer\n"
            "TARGET = 'server.events'\n"
            "def run(dynamic):\n"
            "    read()\n"
            "    sp.run(['python', '-m', 'server.cli'])\n"
            "    http.get('/query')\n"
            "    peer(TARGET)\n"
            "    peer(dynamic)\n"
        )
    }
    units = [
        ("c1.run", "module:client/main.py", "function", "run", 5, 0),
        ("c2.read", "module:server/api.py", "function", "read", 1, 0),
    ]
    calls = [("c1.run", "c2.read", 6, 4)]
    rows = project_call_sites(
        source, units, calls, _ownership(callers, provider, duplicate)
    )
    by_line = {row[4]: row for row in rows}
    assert len({row[0] for row in rows}) == 5
    assert by_line[6][2] == "c2.read"
    assert by_line[6][8:] == ("resolved", "C1", "C1", "C2", "C2", "direct")
    assert by_line[7][2] is None and by_line[7][7:9] == ("cli", "unresolved")
    assert by_line[8][2] == "interface:C2.query"
    assert by_line[9][2] == "interface:C2.events"
    assert by_line[10][2] is None and by_line[10][7:9] == ("ipc", "unresolved")


def test_web_call_sites_reuse_code_units_and_keep_computed_targets():
    web = {
        "ui/app.ts": (
            "const before = () => 1;\n"
            "const after = (method: () => void) => {\n"
            "  before();\n"
            "  method();\n"
            "  fetch('/project', {method: 'POST'});\n"
            "};\n"
        )
    }
    units, calls, raw_sites = _web_code_units(web, {}, include_sites=True)
    rows = project_call_sites({}, units, calls, None, web_sites=raw_sites)
    by_line = {row[4]: row for row in rows}
    assert by_line[3][2] == "code_unit:ui/app.ts:1:15"
    assert by_line[4][7:9] == ("in_process", "unresolved")
    assert by_line[5][6:9] == ("POST /project", "http", "unresolved")


@pytest.mark.parametrize("new_path", [False, True])
def test_prepare_rejects_a_source_change_before_publication(
    tmp_path, monkeypatch, new_path
):
    source = tmp_path / "source.py"
    source.write_text("import pathlib\n")

    def change_sources(*args, **kwargs):
        target = tmp_path / "added.py" if new_path else source
        target.write_text("import os\n")
        return [], [], [], []

    monkeypatch.setattr(projection, "prepare_boundaries", change_sources)
    with pytest.raises(ValueError, match="inputs changed during preparation"):
        projection._prepare(
            tmp_path,
            {
                "changes": None,
                "rebuild": False,
                "force_parse": False,
                "previous": {},
                "options": [None, [], []],
                "control_root": str(tmp_path),
                "structure_snapshot": None,
            },
        )


@pytest.mark.parametrize(
    "declaration",
    [
        "    from local import api as subprocess\n",
        "    def subprocess():\n        return None\n",
        "    class subprocess:\n        pass\n",
    ],
)
def test_shadowed_imports_do_not_resolve_to_external_transport(declaration):
    provider = _component(
        "C2",
        "server",
        {
            "server": {
                "probe": {"transport": "cli", "module": "server.cli"},
            }
        },
        process={"runtime": True},
    )
    source = {
        "client/main.py": (
            "import subprocess\ndef run():\n"
            + declaration
            + "    subprocess.run(['python', '-m', 'server.cli'])\n"
        )
    }
    [row] = project_call_sites(source, [], [], _ownership(provider))
    assert row[2] is None and row[8] == "unresolved"
