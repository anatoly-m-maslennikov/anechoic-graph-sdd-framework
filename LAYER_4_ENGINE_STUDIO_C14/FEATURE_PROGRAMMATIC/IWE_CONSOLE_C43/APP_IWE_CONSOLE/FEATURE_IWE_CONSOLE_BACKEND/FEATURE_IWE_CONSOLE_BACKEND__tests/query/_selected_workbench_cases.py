"""Exercise selected Workbench publication through the owned fixtures."""

import asyncio
import json
from pathlib import Path

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__tests.query._selected_publication_fixtures import (
    _INLINE,
    _SQL,
    _carrier,
    _configure_graph,
    _project,
    _public_workbench,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__tests.query._selected_rebuild_cases import (
    _routed_rebuilds,
)


async def _routed_workbench(args, *, selected):
    async with _public_workbench(args) as client:

        async def call(route, arguments, status=200):
            reply = await client.post(
                f"/anechoic/Example/api/{route}", json=arguments
            )
            assert reply.status_code == status, (route, arguments, reply.text)
            return reply.json()

        async def interface(operation, **arguments):
            return await call(
                "interface", {"operation": operation, "arguments": arguments}
            )

        run, rows, check = await _check_query_delivery(call, args, selected)
        await _check_saved_queries(call, interface, args, rows)
        malformed = await call("run", {"sql": _SQL, "save": "false"}, 400)
        assert malformed["code"] == "tool_input_invalid"
        external = await call("page", {"query_id": "unknown", **_INLINE}, 400)
        assert external["code"] == "value_error"
        graph_rows = await _routed_rebuilds(call, run)

        receipt = await _check_routed_lifecycle(client, call, selected)
        return (
            {key: value for key, value in run.items() if key != "query_id"},
            check,
            receipt["source"],
            graph_rows,
        )


def public_c116_workbench_selected_and_current(tmp_path, sealed, monkeypatch):
    monkeypatch.setenv("ANECHOIC_WORKBENCH_STORAGE", "memory")
    monkeypatch.setenv("ANECHOIC_JOURNAL_STORAGE", "files")
    outcomes = []
    for kernel in ("Current", "C115"):
        selected = kernel == "C115"
        if selected:
            monkeypatch.setenv("ANECHOIC_DATABASE_KERNEL", kernel)
        else:
            monkeypatch.delenv("ANECHOIC_DATABASE_KERNEL", raising=False)
        control, args = _project(tmp_path / kernel, sealed)
        _carrier(control, 2)
        _configure_graph(control, args, {"python_roots": ["src"]})
        package = tmp_path / kernel / "src/pkg"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("")
        (package / "entry.py").write_text("import pkg.helper\n")
        (package / "helper.py").write_text("VALUE = 1\n")
        outcomes.append(
            asyncio.run(_routed_workbench(args, selected=selected))
        )
    assert outcomes[0][:-1] == outcomes[1][:-1]
    current_graph, current_remap = outcomes[0][-1]
    selected_graph, selected_remap = outcomes[1][-1]
    assert current_graph == selected_graph
    assert current_remap == selected_remap, (
        "ops.query_log_records remapping of the retained Atom Result",
        {"Current": current_remap, "C115": selected_remap},
    )


async def _view_operations(call, interface, *, root, rows):
    workspace = await interface("workspace_open", session_id="session")
    assert workspace["project_root"] == root
    key = {"workspace_id": workspace["workspace_id"]}
    ids = {**key, "view_id": workspace["active_view_id"]}
    assert (await interface("workspace_list"))["items"] == [key]
    assert (await interface("workspace_get", **key))["active_view_id"] == ids[
        "view_id"
    ]
    update = await interface(
        "view_update", **ids, sql=_SQL, expected_revision=0
    )
    assert update["revision"] == 1
    assert (await interface("view_check", **ids))["valid"]
    run = await interface("view_run", **ids)
    view = await interface("view_fetch", **ids, **_INLINE)
    assert view["query_id"] == run["query_id"]
    assert view["rows"] == rows
    saved_run = await interface("view_run", **ids, save=True)
    saved_view = await call("view-save", ids)
    for op, arguments in (("view_create", key), ("view_duplicate", ids)):
        created = await interface(op, **arguments)
        other = {**key, "view_id": created["view_id"]}
        await interface("view_rename", **other, name="Renamed")
        assert (await interface("view_get", **other))["name"] == "Renamed"
        focus = await interface("view_focus", **other)
        assert focus["active_view_id"] == other["view_id"]
        await interface("view_remove", **other)
    assert len((await interface("view_list", **key))["views"]) == 1
    return saved_run, saved_view


async def _check_query_delivery(call, args, selected):
    run = await call("run", {"sql": _SQL, **_INLINE})
    rows = run["rows"]
    assert rows == [["AN-S-1"], ["AN-S-2"]]
    page = await call("page", {"query_id": run["query_id"], **_INLINE})
    assert page == run
    check = await call("check", {"sql": _SQL})
    assert check["valid"]
    schema = await call("schema", {})
    reference = {"name": "reference", "type": "VARCHAR"}
    assert reference in schema["tables"]["atoms"]
    exported = await call("run", {"sql": _SQL, "result_delivery": "file"})
    report = Path(exported["result_file"]["path"])
    assert report.is_absolute() == selected
    assert (
        json.loads((Path(args.project_root) / report).read_bytes())["rows"]
        == rows
    )
    return run, rows, check


async def _check_saved_queries(call, interface, args, rows):
    saved_run = await call(
        "run", {"sql": _SQL, **_INLINE, "save": True, "name": "Run"}
    )
    bookmark = await call("view-save", {"sql": _SQL, "name": "Bookmark"})
    view_run, view_save = await _view_operations(
        call,
        interface,
        root=args.project_root,
        rows=rows,
    )
    saved = (saved_run, bookmark, view_run, view_save)
    assert [value["kind"] for value in saved] == [
        "query",
        "view",
        "query",
        "view",
    ]
    assert len((await call("saved-list", {}))["items"]) == len(saved)
    for value in saved:
        loaded = await call("load", {"reference": value["saved_query_id"]})
        assert loaded["sql"] == _SQL
        assert loaded["kind"] == value["kind"]
    log = (await interface("query_log_list"))["items"][0]
    assert await interface("query_log_get", log_id=log["log_id"]) == log


async def _check_routed_lifecycle(client, call, selected):
    effect = await client.post(
        "/",
        json={
            "name": "atom_lifecycle_change_atom_status",
            "arguments": {
                "atom_id": "AN-S-2",
                "target_status": "archived",
            },
            "session_id": None,
            "public_base_url": None,
        },
    )
    assert effect.status_code == 200
    receipt = effect.json()["result"]["value"]
    assert receipt["status"] == "completed"
    if selected:
        assert receipt["publication"]["state"] == "published"
        assert (await call("run", {"sql": _SQL, **_INLINE}))["rows"] == [
            ["AN-S-1"]
        ]
    return receipt
