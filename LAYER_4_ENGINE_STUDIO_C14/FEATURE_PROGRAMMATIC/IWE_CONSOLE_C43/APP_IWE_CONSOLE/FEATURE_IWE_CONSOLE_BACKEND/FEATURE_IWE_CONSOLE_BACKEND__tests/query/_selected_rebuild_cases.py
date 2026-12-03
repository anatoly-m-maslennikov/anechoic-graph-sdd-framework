"""Exercise selected Workbench publication through the owned fixtures."""

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.FEATURE_IWE_CONSOLE_BACKEND__tests.query._selected_publication_fixtures import (
    _INLINE,
    _SQL,
)


async def _routed_rebuilds(call, atom_result):
    async def rebuild(target):
        receipt = await call("rebuild", {"target": target})
        assert receipt["target"] == target
        assert receipt["status"] == "ready"
        return receipt["result_ids"]

    old_id = atom_result["query_id"]
    for target in (
        f"workbench_results.query_{old_id}",
        "mrt.atoms",
        "workbench_results",
    ):
        new_id = (await rebuild(target))[old_id]
        assert new_id != old_id
        await call("page", {"query_id": old_id, **_INLINE}, 400)
        page = await call("page", {"query_id": new_id, **_INLINE})
        assert page["rows"] == atom_result["rows"]
        old_id = new_id
    observation_ids = await rebuild("ops.query_log_records")
    observation_remapped = old_id in observation_ids
    if observation_remapped:
        previous = old_id
        old_id = observation_ids[previous]
        assert old_id != previous
        await call("page", {"query_id": previous, **_INLINE}, 400)
    page = await call("page", {"query_id": old_id, **_INLINE})
    assert page["rows"] == atom_result["rows"]

    graph_rows = await _check_graph_rebuilds(call, rebuild)
    return graph_rows, observation_remapped


async def _check_graph_rebuilds(call, rebuild):
    await rebuild("mrt.realization_edges")
    sql = (
        "SELECT s.relative_path, t.relative_path "
        "FROM import_edges e JOIN import_nodes s ON e.source_key = s.node_key "
        "JOIN import_nodes t ON e.target_key = t.node_key "
        "WHERE NOT e.derived ORDER BY ALL"
    )
    graph = await call("run", {"sql": sql, **_INLINE})
    expected = [["src/pkg/entry.py", "src/pkg/helper.py"]]
    assert graph["rows"] == expected
    new_ids = await rebuild("int.realization_import_sites")
    page = await call(
        "page", {"query_id": new_ids[graph["query_id"]], **_INLINE}
    )
    assert page["rows"] == expected
    atom = await call("run", {"sql": _SQL, **_INLINE})
    final = await rebuild("all")
    assert atom["query_id"] in final
    graph_id = new_ids[graph["query_id"]]
    assert graph_id in final
    for prior in (atom, page):
        rebuilt = await call(
            "page", {"query_id": final[prior["query_id"]], **_INLINE}
        )
        assert rebuilt["rows"] == prior["rows"]
    refusal = await call("rebuild", {"target": "unknown_table"}, 400)
    assert refusal["code"] == "value_error"
    assert "Unknown Workbench rebuild target" in refusal["error"]
    return graph["rows"]
