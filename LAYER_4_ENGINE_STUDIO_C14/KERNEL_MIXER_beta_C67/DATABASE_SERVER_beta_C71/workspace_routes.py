"""Serve Workspace operations and rebuild cached results."""

import duckdb
from starlette.responses import JSONResponse

from .query_results import ProjectGraphPending
from .saved_query_journal import SAVED_QUERY_OPERATIONS


def _workspace_provider(operation, store, history, saved_queries):
    if operation in SAVED_QUERY_OPERATIONS:
        return saved_queries
    if operation in {"query_log_list", "query_log_get"}:
        return history
    return store


def workspace_route(
    store, instance_id, lock, history, saved_queries, read_object, _error
):
    async def workspace(request):
        if store is None:
            return _error(
                "workspace_unavailable", "Project root is unavailable", 409
            )
        try:
            data = await read_object(
                request, 65536, {"instance_id", "operation", "arguments"}
            )
            if data["instance_id"] != instance_id:
                return _error(
                    "foreign_instance", "Instance does not match", 403
                )
            if not isinstance(data["operation"], str) or not isinstance(
                data["arguments"], dict
            ):
                raise ValueError("Invalid Workspace request")
            with lock:
                operation, arguments = data["operation"], data["arguments"]
                provider = _workspace_provider(
                    operation, store, history, saved_queries
                )
                if operation in SAVED_QUERY_OPERATIONS and provider is None:
                    return _error(
                        "workspace_unavailable",
                        "Saved query storage is unavailable",
                        409,
                    )
                result = provider.invoke(operation, arguments)
            return JSONResponse({"result": result})
        except ProjectGraphPending as error:
            return _error("project_graph_pending", str(error), 409)
        except (ValueError, TypeError, UnicodeError, duckdb.Error) as error:
            return _error("workspace_error", str(error), 400)
        except OSError:
            return _error(
                "workspace_unavailable",
                "Workspace storage is unavailable",
                409,
            )

    return workspace


def rebuild_route(
    connection,
    instance_id,
    lock,
    queries,
    workspaces,
    journal_sync,
    read_object,
    _error,
):
    async def rebuild(request):
        try:
            data = await read_object(request, 65536, {"instance_id", "target"})
            if data["instance_id"] != instance_id:
                return _error(
                    "foreign_instance", "Instance does not match", 403
                )
            with lock:
                generation = connection.execute(
                    "SELECT id FROM ops_generation"
                ).fetchone()
                if generation is None:
                    return _error(
                        "generation_required",
                        "Generation admission required",
                        409,
                    )
                if journal_sync is not None:
                    journal_sync()
                replacements = queries.rebuild(connection, data["target"])
                if workspaces is not None:
                    workspaces.replace_results(replacements)
            return _rebuild_response(replacements)
        except ProjectGraphPending as error:
            return _error("project_graph_pending", str(error), 409)
        except (ValueError, TypeError, duckdb.Error) as error:
            return _error("invalid_query", str(error), 400)
        except OSError, RuntimeError:
            return _error(
                "journal_unavailable", "Work Journal is unavailable", 409
            )

    return rebuild


def _rebuild_response(replacements):
    return JSONResponse(
        {
            "result": {
                "result_ids": {
                    key: value["query_id"]
                    for key, value in replacements.items()
                }
            }
        }
    )
