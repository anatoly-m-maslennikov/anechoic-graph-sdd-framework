"""Assemble database server routes in their declared order."""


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
            "/spec-snapshot",
            s.spec_snapshot_route(
                c.connection,
                c.instance_id,
                c.manifest_sha256,
                c.lock,
                s._read_object,
                s._error,
            ),
            methods=["GET", "PUT"],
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
