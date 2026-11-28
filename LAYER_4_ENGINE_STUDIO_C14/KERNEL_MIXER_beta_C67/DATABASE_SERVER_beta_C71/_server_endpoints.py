"""HTTP handlers for the database server."""


def _workspace_route(s, store, instance_id, lock, history, saved_queries):

    async def workspace(request):
        if store is None:
            return s._error(
                "workspace_unavailable", "Project root is unavailable", 409
            )
        try:
            data = await s._read_object(
                request, 65536, {"instance_id", "operation", "arguments"}
            )
            if data["instance_id"] != instance_id:
                return s._error(
                    "foreign_instance", "Instance does not match", 403
                )
            if not isinstance(data["operation"], str) or not isinstance(
                data["arguments"], dict
            ):
                raise ValueError("Invalid Workspace request")
            with lock:
                operation, arguments = (data["operation"], data["arguments"])
                provider = s._workspace_provider(
                    operation, store, history, saved_queries
                )
                if operation in s.SAVED_QUERY_OPERATIONS and provider is None:
                    return s._error(
                        "workspace_unavailable",
                        "Saved query storage is unavailable",
                        409,
                    )
                result = provider.invoke(operation, arguments)
            return s.JSONResponse({"result": result})
        except s.ProjectGraphPending as error:
            return s._error("project_graph_pending", str(error), 409)
        except (ValueError, TypeError, UnicodeError, s.duckdb.Error) as error:
            return s._error("workspace_error", str(error), 400)
        except OSError:
            return s._error(
                "workspace_unavailable",
                "Workspace storage is unavailable",
                409,
            )

    return workspace


def _rebuild_route(
    s, connection, instance_id, lock, queries, workspaces, journal_sync
):

    async def rebuild(request):
        try:
            data = await s._read_object(
                request, 65536, {"instance_id", "target"}
            )
            if data["instance_id"] != instance_id:
                return s._error(
                    "foreign_instance", "Instance does not match", 403
                )
            with lock:
                if (
                    connection.execute(
                        "SELECT id FROM ops_generation"
                    ).fetchone()
                    is None
                ):
                    return s._error(
                        "generation_required",
                        "Generation admission required",
                        409,
                    )
                if journal_sync is not None:
                    journal_sync()
                replacements = queries.rebuild(connection, data["target"])
                if workspaces is not None:
                    workspaces.replace_results(replacements)
            ids = {
                key: value["query_id"] for key, value in replacements.items()
            }
            return s.JSONResponse({"result": {"result_ids": ids}})
        except s.ProjectGraphPending as error:
            return s._error("project_graph_pending", str(error), 409)
        except (ValueError, TypeError, s.duckdb.Error) as error:
            return s._error("invalid_query", str(error), 400)
        except OSError, RuntimeError:
            return s._error(
                "journal_unavailable", "Work Journal is unavailable", 409
            )

    return rebuild


def _schema_route(s, connection, instance_id, lock):

    async def schema(request):
        if list(request.query_params.multi_items()) != [
            ("instance_id", instance_id)
        ]:
            return s._error("foreign_instance", "Instance does not match", 403)
        with lock:
            if (
                connection.execute("SELECT id FROM ops_generation").fetchone()
                is None
            ):
                return s._error(
                    "generation_required", "Generation admission required", 409
                )
            return s.JSONResponse({"result": s.public_schema(connection)})

    return schema


def _artifact_route(s, connection, instance_id, lock):

    async def artifact(request):
        if list(request.query_params.multi_items()) != [
            ("instance_id", instance_id)
        ]:
            return s._error("foreign_instance", "Instance does not match", 403)
        if request.url.path == "/model" and s.managed(connection):
            with lock:
                state = s.managed(connection)
                generation = connection.execute(
                    "SELECT id FROM ops_generation"
                ).fetchone()
                if not generation or not state[1]:
                    return s._error("generation_required", state[2], 409)
                row = (generation[0], state[1])
        else:
            reader = (
                s.reviewed_native_model
                if request.url.path == "/model"
                else s.read_structure
            )
            row = reader(connection, lock)
        if row is None:
            return s._error(
                "generation_required", "Generation admission required", 409
            )
        return s.Response(
            row[1],
            media_type="application/json",
            headers={"x-anechoic-generation": row[0]},
        )

    return artifact


def _health_route(s, connection, instance_id, manifest_sha256, lock):

    async def health(request):
        with lock:
            row = connection.execute(
                "SELECT id FROM ops_generation"
            ).fetchone()
            pending = s.archive_pending(connection)
        return s.JSONResponse(
            {
                "result": {
                    "instance_id": instance_id,
                    "pid": s.os.getpid(),
                    "manifest_sha256": manifest_sha256,
                    "ready": row is not None,
                    "archive_pending": pending,
                    "generation": row[0] if row else None,
                }
            }
        )

    return health
