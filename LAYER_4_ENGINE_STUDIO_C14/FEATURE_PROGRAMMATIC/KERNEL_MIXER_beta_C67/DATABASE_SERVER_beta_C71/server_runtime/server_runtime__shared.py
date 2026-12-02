"""Open journal sources and serve the private socket."""

import json
from contextlib import closing


def _open_sources(s, args, parser, resources):
    native = args.journal_storage == "duckdb"
    root = args.project_root
    if native and root is None:
        parser.error("DuckDB Journal storage requires --project-root")
    if args.journal_relative is not None and root is None:
        parser.error("--journal-relative requires --project-root")
    file_journal = (
        (root, args.journal_relative)
        if args.journal_relative is not None
        else None
    )
    if file_journal is not None:
        s._file_binding(*file_journal)
    journal_sync = None

    def mount(connection):
        nonlocal journal_sync
        source = resources.enter_context(
            closing(s.initialize_journal(connection, root))
        )
        journal_sync = s.partial(s.sync_journal, connection, source, root)

    connection = s.open_database(
        args.database_path,
        args.manifest_sha256,
        args.instance_id,
        mount_journal=mount if native else None,
        file_journal=file_journal,
    )
    if not native and file_journal is not None:
        journal_sync = s.partial(
            s.sync_file_journal, connection, *file_journal
        )
    saved_queries = (
        s.SavedQueryJournal(
            connection, root, args.journal_relative, native=native
        )
        if root is not None
        else None
    )
    return (connection, journal_sync, saved_queries)


def _serve(
    s, connection, socket, args, ttl, journal_sync, saved_queries, level
):
    s.os.umask(63)
    bound = False
    try:
        with s.unix_socket.socket(s.unix_socket.AF_UNIX) as listener:
            listener.bind(str(socket))
            bound = True
            listener.listen(128)
            app = s.create_app(
                connection,
                args.instance_id,
                args.manifest_sha256,
                args.project_root,
                ttl,
                journal_sync,
                saved_queries,
                spec_write_grant=s.os.environ.get(
                    "ANECHOIC_BETA_SPEC_WRITE_GRANT"
                ),
            )
            server = s.uvicorn.Server(
                s.uvicorn.Config(
                    app,
                    log_level=level.lower(),
                    access_log=False,
                    log_config=s.http_log_config(),
                )
            )
            server.run(sockets=[listener])
    finally:
        connection.close()
        if bound:
            socket.unlink(missing_ok=True)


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


def _routes_0(s, c):
    return [
        s.Route(
            "/health",
            s._health_route(
                c.connection, c.instance_id, c.manifest_sha256, c.lock
            ),
        ),
        s.Route(
            "/schema", s._schema_route(c.connection, c.instance_id, c.lock)
        ),
    ]


def _routes_1(s, c):
    return [
        s.Route(
            "/database/write",
            s.spec_staging.write_route(
                c.connection,
                c.instance_id,
                c.manifest_sha256,
                c.spec_write_grant,
                c.lock,
                s._read_object,
                s._error,
            ),
            methods=["POST"],
        ),
        s.Route(
            "/ingestion/issues",
            s.ingestion_issues.route(
                c.connection, c.instance_id, c.lock, s._read_object, s._error
            ),
            methods=["GET", "PUT"],
        ),
    ]


def _routes_2(s, c):
    return [
        s.Route(
            "/flow/events",
            s.flow_route(
                c.connection, c.instance_id, c.lock, s._read_object, s._error
            ),
            methods=["POST"],
        ),
        s.Route(
            "/database",
            s.database_route(
                c.connection,
                c.instance_id,
                c.lock,
                c.queries,
                c.sync_sources,
                c.project_root,
                c.saved_queries,
                s._read_object,
                s._error,
            ),
            methods=["POST"],
        ),
    ]


def _routes_3(s, c):
    return [
        s.Route(
            "/workspace",
            s._workspace_route(
                c.workspaces, c.instance_id, c.lock, c.history, c.saved_queries
            ),
            methods=["POST"],
        ),
        s.Route(
            "/results/rebuild",
            s._rebuild_route(
                c.connection,
                c.instance_id,
                c.lock,
                c.queries,
                c.workspaces,
                c.sync_sources,
            ),
            methods=["POST"],
        ),
    ]


def _routes_4(s, c):
    return [
        s.Route(
            "/generation/analysis",
            _analysis_route(s, c),
            methods=["GET", "PUT"],
        ),
        s.Route(
            "/generation/reuse",
            s.reuse_route(
                c.connection, c.instance_id, c.lock, s._read_object, s._error
            ),
            methods=["GET", "PUT"],
        ),
        s.Route(
            "/generation/archive",
            s.archive_route(
                c.connection,
                c.instance_id,
                c.manifest_sha256,
                c.lock,
                s._read_object,
                s._error,
            ),
            methods=["PUT"],
        ),
    ]


def _analysis_read(s, c):
    with c.lock:
        basis = s.analysis_projection.graph_basis(c.connection)
        current = s.analysis_projection.analysis_current(c.connection, basis)
        inputs = None
        if not current:
            try:
                graph_rows = c.connection.execute(
                    "SELECT payload FROM ops_graph_analysis_input_parts ORDER BY ordinal"
                ).fetchall()
                spec_rows = c.connection.execute(
                    "SELECT payload FROM ops_analysis_spec_inputs"
                ).fetchall()
                if graph_rows and len(spec_rows) == 1:
                    graph = json.loads("".join(row[0] for row in graph_rows))
                    graph["nodes"] = c.connection.execute(
                        "SELECT * FROM mrt_real_graph_import_nodes ORDER BY ALL"
                    ).fetchall()
                    graph["test_edges"] = c.connection.execute(
                        "SELECT * FROM mrt_real_graph_test_edges ORDER BY ALL"
                    ).fetchall()
                    inputs = {
                        "graph": graph,
                        "specs": json.loads(spec_rows[0][0]),
                    }
            except s.duckdb.CatalogException:
                pass
    return s.JSONResponse(
        {"result": {"basis": basis, "current": current, "inputs": inputs}}
    )


def _analysis_route(s, c):
    async def analysis(request):
        try:
            if request.method == "GET":
                if request.query_params.get("instance_id") != c.instance_id:
                    return s._error(
                        "foreign_instance", "Instance does not match", 403
                    )
                return _analysis_read(s, c)
            data = await s._read_object(
                request,
                64 * 1024 * 1024,
                {"instance_id", "basis", "code", "specs", "bindings"},
                {"instance_id", "basis", "code", "specs", "bindings", "state"},
                {"instance_id", "basis", "batch_artifact"},
            )
            if data["instance_id"] != c.instance_id:
                return s._error(
                    "foreign_instance", "Instance does not match", 403
                )
            if "batch_artifact" in data:
                from starlette.concurrency import run_in_threadpool
                from ..storage.generation.generation_batch import read_batch

                batch = await run_in_threadpool(
                    read_batch, data["batch_artifact"], "anechoic-analysis-"
                )
                if (
                    batch["carrier_hashes"] != {}
                    or set(batch["snapshot"]) != {"spec_sizes"}
                    or not isinstance(batch["graph"], dict)
                    or set(batch["graph"])
                    != {
                        "analysis_code",
                        "analysis_bindings",
                        "state_effect_findings",
                    }
                ):
                    raise ValueError("Invalid analysis batch contents")
                data = data | {
                    "code": batch["graph"]["analysis_code"],
                    "bindings": batch["graph"]["analysis_bindings"],
                    "state": batch["graph"]["state_effect_findings"],
                    "specs": batch["snapshot"]["spec_sizes"],
                }
            with c.lock:
                s.analysis_projection.publish_analysis(
                    c.connection,
                    data["basis"],
                    data["code"],
                    data["specs"],
                    data["bindings"],
                    data.get("state"),
                )
            return s.JSONResponse({"result": {"published": True}})
        except (OSError, ValueError, TypeError, s.duckdb.Error) as error:
            return s._error("invalid_analysis", str(error), 409)

    return analysis


def _routes_5(s, c):
    return [
        s.Route(
            "/generation/compiler",
            s.compiler_refresh_route(
                c.connection,
                c.instance_id,
                c.manifest_sha256,
                c.lock,
                s._read_object,
                s._error,
            ),
            methods=["PUT"],
        ),
        s.Route(
            "/generation/native",
            s.native_generation_route(
                c.connection,
                c.instance_id,
                c.manifest_sha256,
                c.lock,
                s._read_object,
                s._error,
            ),
            methods=["PUT"],
        ),
    ]


def _routes_6(s, c):
    return [
        s.Route(
            "/generation/native-delta",
            s.native_generation_route(
                c.connection,
                c.instance_id,
                c.manifest_sha256,
                c.lock,
                s._read_object,
                s._error,
            ),
            methods=["PUT"],
        ),
        s.Route(
            "/generation",
            s.generation_route(
                c.connection,
                c.instance_id,
                c.manifest_sha256,
                c.lock,
                c.queries,
                c.workspaces,
                c.sync_sources,
                s._read_object,
                s._error,
            ),
            methods=["PUT"],
        ),
    ]


def _routes_7(s, c):
    return [
        s.Route(
            "/database/read",
            s.database_route(
                c.connection,
                c.instance_id,
                c.lock,
                None,
                None,
                c.project_root,
                None,
                s._read_object,
                s._error,
                read_only=True,
                read_spec=s.spec_staging.reader(
                    c.connection, c.manifest_sha256, s._error
                ),
            ),
            methods=["POST"],
        ),
        s.Route(
            "/model", s._artifact_route(c.connection, c.instance_id, c.lock)
        ),
        s.Route(
            "/structure",
            s._artifact_route(c.connection, c.instance_id, c.lock),
        ),
    ]


def routes(s, c):
    return (
        _routes_0(s, c)
        + _routes_1(s, c)
        + _routes_2(s, c)
        + _routes_3(s, c)
        + _routes_4(s, c)
        + _routes_5(s, c)
        + _routes_6(s, c)
        + _routes_7(s, c)
    )
