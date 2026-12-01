"""Expose the admitted read-only Kernel query slice."""

import os
import sys

import httpx2
from pydantic import ValidationError
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

from . import _api_routes
from ._api_descriptors import query_descriptors
from .CORE.CORE__shared import TOOL_REST_PATH
from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
    tool_failure as failure,
)

from .CORE.CORE__shared import Readiness, peer
from .CORE.CORE__shared import (
    Page,
    PageRequest,
    Query,
    Sql,
    SqlResult,
    ToolRequest as ToolRequest,
    WorkerRuns as WorkerRuns,
)
from .CORE.CORE__shared import atom_document
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared import (
    descriptors as lifecycle_descriptors,
    invoke as invoke_direct_lifecycle,
)
from runtime_settings_CS7.runtime_settings_CS7__public import (
    atom_lifecycle_routing,
)
from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
    TOOL_REST_PATH as CONTRACT_TOOL_PATH,
)
from .OPERATIONS.OPERATIONS__shared import (
    lifecycle,
    projection,
    saved_sql,
    view_tools,
    workspace,
)
from .query_contract import query_schema
from .CORE.CORE__shared import read_schema

PROJECTION_TOOLS = frozenset(
    {
        "iwe_console_status",
        "iwe_console_abort",
        "workbench_status",
        "workbench_abort",
        "query_rebuild",
    }
)
SAVED_TOOLS = frozenset({"query_load", "query_saved_list", "view_save"})
WORKSPACE_TOOLS = frozenset(
    {
        "workspace_open",
        "workspace_list",
        "workspace_get",
        "query_log_list",
        "query_log_get",
    }
)
WORKSPACE_TOOLS |= frozenset(view_tools.MODELS)
LIFECYCLE_TOOLS = frozenset(lifecycle.descriptors())
DIRECT_LIFECYCLE_TOOLS = frozenset(lifecycle_descriptors())


async def invoke_lifecycle(name, arguments, database, jobs, binding, instance):
    if name in DIRECT_LIFECYCLE_TOOLS or atom_lifecycle_routing() == "direct":
        return await invoke_direct_lifecycle(
            name, arguments, database, binding, instance
        )
    return await lifecycle.invoke(name, arguments, jobs, binding, instance)


def descriptor():
    return {
        "name": "query_run",
        "description": (
            "Run one read-only SQL query and optionally save a Bookmark "
            "in the selected Project."
        ),
        "annotations": {
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": False,
        },
        "inputSchema": query_schema(),
    }


def descriptors():
    result = query_descriptors(descriptor)
    result.update(projection.descriptors())
    result.update(saved_sql.descriptors())
    result.update(workspace.descriptors())
    result.update(view_tools.descriptors())
    result.update(lifecycle.descriptors())
    result.update(lifecycle_descriptors())
    result[atom_document.NAME] = atom_document.descriptor()
    return result


async def body(request):
    data = bytearray()
    async for chunk in request.stream():
        if len(data) + len(chunk) > 65536:
            raise ValueError("Request is too large")
        data.extend(chunk)
    return data


def refusal(status):
    if "error" in status:
        return JSONResponse(
            {"error": status["error"]},
            status_code=503 if status["state"] == "unavailable" else 200,
        )
    code = (
        "project_build_pending"
        if status["state"] == "pending"
        else "project_build_unavailable"
    )
    message = (
        "The Project projection is still starting"
        if code == "project_build_pending"
        else "The Project projection is unavailable"
    )
    return JSONResponse(
        failure(code, message),
        status_code=503 if status["state"] == "unavailable" else 200,
    )


def worker_runs_route(jobs, instance):
    return _api_routes.worker_runs_route(sys.modules[__name__], jobs, instance)


async def run_query(database, instance, name, arguments, *, context=None):
    try:
        if any(value is None for value in arguments.values()):
            raise ValueError("Null query arguments are not supported")
        model = {
            "query_run": Query,
            "query_page": PageRequest,
            "query_check": Sql,
        }[name]
        query = model.model_validate(arguments)
        fields = (
            {"sql": query.sql}
            if name == "query_check"
            else query.kernel_fields()
        )
    except (ValidationError, ValueError, UnicodeError) as error:
        return failure("tool_input_invalid", str(error))
    try:
        response = await peer(
            database,
            "POST",
            "/database",
            json={"instance_id": instance, **fields},
        )
        if "error" in response:
            error = response["error"]
            if (
                isinstance(error, dict)
                and error.get("code") == "project_graph_pending"
            ):
                return failure("project_graph_pending", error["message"])
            return failure(
                "query_error",
                str(error.get("message", "Query failed"))
                if isinstance(error, dict)
                else "Query failed",
            )
        return query_result(response, name, query, arguments, context)
    except ValidationError, ValueError, TypeError, KeyError:
        return failure("workbench_unavailable", "Invalid Kernel response")
    except httpx2.HTTPError:
        return failure("workbench_unavailable", "Kernel unavailable")


def query_result(response, name, query, arguments, context):
    value = response["result"]
    if name == "query_check":
        result = SqlResult.model_validate(value)
        value = {
            "valid": True,
            "columns": value["columns"],
            "sql": query.sql,
            "row_count": len(result.rows),
            "column_count": len(result.columns),
        }
    else:
        Page.model_validate(value)
        if name == "query_run" and query.save:
            try:
                value = saved_sql.present_run(
                    value, arguments, context or saved_sql.LinkContext()
                )
            except ValueError:
                return failure(
                    "workbench_unavailable", "Invalid saved query response"
                )
    return {"result": {"value": value, "text": None}}


async def _invoke_direct(
    data,
    database,
    jobs,
    worker_binding,
    instance,
    project_name,
    workbench_public_url,
):
    if data.name in PROJECTION_TOOLS:
        result = await projection.invoke(
            data.name, data.arguments, database, jobs, worker_binding, instance
        )
    elif data.name == atom_document.NAME:
        result = await atom_document.invoke(
            data.arguments, jobs, worker_binding, instance
        )
    elif data.name in LIFECYCLE_TOOLS or data.name in DIRECT_LIFECYCLE_TOOLS:
        result = await invoke_lifecycle(
            data.name, data.arguments, database, jobs, worker_binding, instance
        )
    elif data.name == "query_schema":
        result = await read_schema(database, instance, data.arguments)
    else:
        context = saved_sql.LinkContext(
            project_name=project_name,
            base=data.public_base_url,
            root=data.asserted_project_root,
            configured_url=workbench_public_url,
        )
        result = await execute_core(
            database,
            instance,
            data.name,
            data.arguments,
            context,
            data.session_id,
        )
    code = result.get("error", {}).get("code")
    return JSONResponse(
        result, status_code=503 if code == "workbench_unavailable" else 200
    )


def expand_blacklist(blacklist):
    blacklist = set(blacklist)
    for suffix in ("status", "abort"):
        aliases = {f"workbench_{suffix}", f"iwe_console_{suffix}"}
        if blacklist & aliases:
            blacklist |= aliases
    return tuple(sorted(blacklist))


def health_route(readiness, instance, digest):
    async def health(_request):
        status = await readiness.status()
        result = {
            "instance_id": instance,
            "manifest_sha256": digest,
            "pid": os.getpid(),
            "state": "unavailable",
            "kernel_pid": None,
            **status,
        }
        return JSONResponse(
            result,
            status_code=503 if status["state"] == "unavailable" else 200,
        )

    return health


def catalog_route(tools, blacklist, instance):
    async def catalog(request):
        if list(request.query_params.multi_items()) != [
            ("instance_id", instance)
        ]:
            return JSONResponse(
                failure("value_error", "Invalid Tool request binding")
            )
        visible = [
            tool for name, tool in tools.items() if name not in blacklist
        ]
        return JSONResponse(
            {"result": {"tools": visible, "blacklist": list(blacklist)}}
        )

    return catalog


def create_app(
    instance,
    digest,
    project_root,
    database,
    jobs,
    *,
    host_root=None,
    blacklist=(),
    worker_binding=None,
    project_name=None,
    workbench_public_url=None,
):
    blacklist = expand_blacklist(blacklist)
    readiness = Readiness(instance, digest, database, jobs)
    tools = descriptors()

    invoke = _api_routes.tool_route(
        sys.modules[__name__],
        instance,
        project_root,
        host_root,
        tools,
        blacklist,
        readiness,
        database,
        jobs,
        worker_binding,
        project_name,
        workbench_public_url,
    )

    return Starlette(
        routes=[
            Route("/health", health_route(readiness, instance, digest)),
            Route(
                CONTRACT_TOOL_PATH, catalog_route(tools, blacklist, instance)
            ),
            Route(CONTRACT_TOOL_PATH, invoke, methods=["POST"]),
            Route(TOOL_REST_PATH, catalog_route(tools, blacklist, instance)),
            Route(TOOL_REST_PATH, invoke, methods=["POST"]),
            Route("/jobs/worker-runs", worker_runs_route(jobs, instance)),
        ]
    )


async def execute_core(database, instance, name, args, context, session):
    if name in SAVED_TOOLS:
        return await saved_sql.invoke(name, args, database, instance, context)
    if name in WORKSPACE_TOOLS:
        return await workspace.invoke(
            name, args, database, instance, session, context
        )
    return await run_query(database, instance, name, args, context=context)
