"""Exercise the read, query, Workspace and View MCP actions."""

_SQL = "SELECT reference FROM atoms ORDER BY reference LIMIT 2"
_INLINE = {"result_delivery": "inline", "result_format": "json_matrix"}


async def exercise_queries(run_case, call, selection, run_id):
    await run_case("queries", _query_tools, call, selection, run_id)
    await run_case("workspace", _workspace, call)


async def _query_tools(call, selection, run_id):
    ref = selection["manifest_ref"].partition("@")[0]
    await call("query_schema")
    await call("query_check", sql=_SQL)
    query = await call("query_run", sql=_SQL, page_size=1, **_INLINE)
    await call(
        "query_page",
        query_id=query.get("query_id", "dev-canary-missing-query"),
        offset=1,
        page_size=1,
        **_INLINE,
    )
    await call("query_template", template="get_atom", reference=ref, **_INLINE)
    await call("iwe_console_atom_document", ref_id=ref)
    await call("iwe_console_status", include_health=True)
    await call("workbench_status", include_health=True)
    await call("local_release_command", run_id=run_id)
    await call("public_release_command", run_id=run_id)
    logs = await call("query_log_list", limit=1)
    items = logs.get("items", [])
    await call(
        "query_log_get",
        log_id=items[0]["log_id"] if items else "dev-canary-missing-log",
    )


async def _workspace(call):
    workspace = {"workspace_id": "dev-canary"}
    await call("workspace_open", session_id=workspace["workspace_id"])
    await call("workspace_list")
    await call("workspace_get", **workspace)
    created = await call(
        "view_create", **workspace, name="Canary result", position="last"
    )
    view = workspace | {
        "view_id": created.get("view_id", "dev-canary-missing-view")
    }
    await call("view_list", **workspace)
    await call("view_get", **view)
    await call("view_update", **view, expected_revision=0, sql=_SQL)
    await call("view_check", **view)
    await call("view_run", **view)
    await call("view_fetch", **view, offset=0, page_size=1, **_INLINE)
    await call("view_focus", **view)
    await call("view_rename", **view, name="Canary renamed")
    duplicate = await call("view_duplicate", **view)
    saved = await call("view_save", **view)
    await call(
        "query_load",
        reference=saved.get("saved_query_id", "dev-canary-missing-save"),
    )
    await call("query_saved_list", limit=1)
    await call(
        "view_remove",
        **workspace,
        view_id=duplicate.get("view_id", view["view_id"]),
    )
