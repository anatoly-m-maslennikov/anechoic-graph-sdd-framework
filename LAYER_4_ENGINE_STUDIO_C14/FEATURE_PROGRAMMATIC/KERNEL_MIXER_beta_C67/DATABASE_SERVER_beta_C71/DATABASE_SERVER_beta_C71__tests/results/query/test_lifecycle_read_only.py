from threading import RLock

import duckdb
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.testclient import TestClient

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_beta_C67.DATABASE_SERVER_beta_C71.database_route import (
    database_route,
)


def test_catalog_read_uses_select_without_journal_sync():
    connection = duckdb.connect(":memory:")
    connection.execute("CREATE TABLE ops_generation (id VARCHAR)")
    connection.execute("INSERT INTO ops_generation VALUES ('catalog-1')")
    sync_calls = []

    async def read_object(request, _, *shapes):
        data = await request.json()
        if set(data) not in shapes:
            raise ValueError("Unexpected fields")
        return data

    def error(code, message, status):
        return JSONResponse(
            {"error": {"code": code, "message": message}}, status_code=status
        )

    route = database_route(
        connection,
        "project-1",
        RLock(),
        None,
        lambda: sync_calls.append("sync"),
        None,
        None,
        read_object,
        error,
        read_only=True,
    )
    with TestClient(
        Starlette(routes=[Route("/database/read", route, methods=["POST"])])
    ) as client:
        response = client.post(
            "/database/read",
            json={
                "instance_id": "project-1",
                "sql": "SELECT id FROM ops_generation",
            },
        )
        assert response.status_code == 200
        assert response.json()["result"]["rows"] == [["catalog-1"]]
        rejected = client.post(
            "/database/read",
            json={
                "instance_id": "project-1",
                "sql": "DELETE FROM ops_generation",
            },
        )
        assert rejected.status_code == 400
        foreign = client.post(
            "/database/read",
            json={
                "instance_id": "other",
                "sql": "SELECT id FROM ops_generation",
            },
        )
        assert foreign.status_code == 403
    assert sync_calls == []
    assert connection.execute("SELECT id FROM ops_generation").fetchall() == [
        ("catalog-1",)
    ]
    connection.close()
