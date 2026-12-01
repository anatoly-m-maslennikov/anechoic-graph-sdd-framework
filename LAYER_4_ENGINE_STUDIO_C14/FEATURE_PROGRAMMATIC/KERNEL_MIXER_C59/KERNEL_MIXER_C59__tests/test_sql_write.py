"""Verify Project binding and atomic write batches against DuckDB."""

from contextlib import closing, nullcontext
from unittest import TestCase

import duckdb
from starlette.applications import Starlette
from starlette.testclient import TestClient

from ..kernel_query.query_database.query_database__shared import (
    sql_write_route,
)


class SQLWriteTests(TestCase):
    def setUp(self):
        self.connection = self.enterContext(closing(duckdb.connect()))
        self.connection.execute(
            "CREATE TABLE records (id INTEGER PRIMARY KEY)"
        )
        route = sql_write_route(
            lambda: nullcontext(self.connection), "project", "writer"
        )
        self.client = self.enterContext(TestClient(Starlette(routes=[route])))

    def write(self, *statements, project="project", grant="writer"):
        return self.client.post(
            "/database/write",
            headers={"Authorization": f"Bearer {grant}"} if grant else {},
            json={
                "instance_id": project,
                "statements": [
                    {"sql": sql, "parameters": params}
                    for sql, params in statements
                ],
            },
        )

    def rows(self):
        return self.connection.execute(
            "SELECT id FROM records ORDER BY id"
        ).fetchall()

    def test_authorized_batch_commits(self):
        response = self.write(
            ("INSERT INTO records VALUES (?)", [1]),
            ("INSERT INTO records VALUES (?)", [2]),
        )
        self.assertEqual(
            (200, {"result": {"executed": 2}}),
            (
                response.status_code,
                response.json(),
            ),
        )
        self.assertEqual([(1,), (2,)], self.rows())

    def test_absent_grant_and_foreign_project_leave_no_effect(self):
        for project, grant in (("project", None), ("other", "writer")):
            response = self.write(
                ("INSERT INTO records VALUES (?)", [1]),
                project=project,
                grant=grant,
            )
            self.assertEqual(403, response.status_code)
        self.assertEqual([], self.rows())

    def test_batch_failure_rolls_back_and_later_write_succeeds(self):
        response = self.write(
            ("INSERT INTO records VALUES (?)", [1]),
            ("INSERT INTO records VALUES (?)", [1]),
        )
        self.assertEqual(400, response.status_code)
        self.assertEqual([], self.rows())
        response = self.write(("INSERT INTO records VALUES (?)", [2]))
        self.assertEqual(200, response.status_code)
        self.assertEqual([(2,)], self.rows())

    def test_batch_refuses_non_write_and_multiple_statements(self):
        for sql in (
            "COMMIT",
            "SELECT 1",
            "INSERT INTO records VALUES (1); COMMIT",
        ):
            response = self.write((sql, []))
            self.assertEqual(400, response.status_code)
        self.assertEqual([], self.rows())
