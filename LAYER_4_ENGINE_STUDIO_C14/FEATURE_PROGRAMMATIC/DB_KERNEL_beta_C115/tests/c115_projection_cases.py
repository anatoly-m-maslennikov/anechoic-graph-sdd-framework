"""Two-project replay and rollback cases for standalone C115 fixtures."""

import os
import subprocess
import tempfile
import time
from pathlib import Path


def run_two_fixture_projects_and_transaction_recovery(
    self, request, SQL, COLUMNS
):
    with tempfile.TemporaryDirectory(
        prefix="c115-fixture-", dir="/private/tmp"
    ) as tmp:
        root = Path(tmp)
        processes = []
        sockets = []
        try:
            self._start_fixture_projects(root, processes, sockets)

            def run(sock, name):
                status, body = request(
                    sock,
                    "/database",
                    {
                        "instance_id": name,
                        "operation": "run",
                        "args": [SQL],
                        "kwargs": {
                            "page_size": 1,
                            "result_delivery": "inline",
                        },
                    },
                )
                self.assertEqual(status, 200)
                self.assertIn("result", body)
                return body["result"]

            self._check_fixture_project_pages(run, sockets)

            self._check_fixture_project_rollback(run, sockets)
        finally:
            for process in processes:
                process.terminate()
            for process in processes:
                process.wait(timeout=5)


def _check_fixture_project_rollback(self, run, sockets, request):
    sock = sockets[0]

    def update(statements):
        return request(
            sock,
            "/database/write",
            {"instance_id": "alpha", "statements": statements},
            "fixture-grant",
        )

    change = {
        "sql": 'UPDATE atoms SET "content.summary" = ? WHERE reference = ?',
        "parameters": ["Changed task", "EX-T-1"],
    }
    self.assertEqual(update([change])[1], {"result": {"executed": 1}})
    failed = update(
        [
            {**change, "parameters": ["Must roll back", "EX-T-1"]},
            {
                "sql": "INSERT INTO missing VALUES (1)",
                "parameters": [],
            },
        ]
    )
    self.assertIn("error", failed[1])
    for path, name, expected in (
        (sock, "alpha", "Changed task"),
        (sockets[1], "beta", "Second task"),
    ):
        result = run(path, name)
        _, body = request(
            path,
            "/database",
            {
                "instance_id": name,
                "operation": "page",
                "args": [result["query_id"], 1],
                "kwargs": {
                    "page_size": 1,
                    "result_delivery": "inline",
                },
            },
        )
        self.assertEqual(body["result"]["rows"], [["EX-T-1", expected]])


def _check_fixture_project_pages(self, run, sockets, request, COLUMNS):
    for sock, name, second in zip(
        sockets, ("alpha", "beta"), ("Example task", "Second task")
    ):
        result = run(sock, name)
        query_id = result.pop("query_id")
        self.assertEqual(
            result,
            {
                "columns": COLUMNS,
                "rows": [["EX-S-1", "Declare Example"]],
                "row_count": 2,
                "source_row_count": 2,
                "column_count": 2,
                "offset": 0,
                "page_size": 1,
                "has_more": True,
            },
        )
        status, body = request(
            sock,
            "/database",
            {
                "instance_id": name,
                "operation": "page",
                "args": [query_id, 1],
                "kwargs": {
                    "page_size": 1,
                    "result_delivery": "inline",
                },
            },
        )
        self.assertEqual(status, 200)
        page = body["result"]
        self.assertEqual(page.pop("query_id"), query_id)
        self.assertEqual(
            page,
            {
                "columns": COLUMNS,
                "rows": [["EX-T-1", second]],
                "row_count": 2,
                "source_row_count": 2,
                "column_count": 2,
                "offset": 1,
                "page_size": 1,
                "has_more": False,
            },
        )


def _start_fixture_projects(self, root, processes, sockets, request):
    for name, second in (
        ("alpha", "Example task"),
        ("beta", "Second task"),
    ):
        project = root / name
        project.mkdir(mode=0o700)
        grant = project / "grant"
        grant.write_text("fixture-grant", encoding="utf-8")
        grant.chmod(0o600)
        sock = project / "s"
        process = subprocess.Popen(
            [
                os.environ["DB_KERNEL_BETA_BINARY"],
                "--fixture-grant",
                str(project / "data.duckdb"),
                str(sock),
                name,
                str(grant),
                os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
            ]
        )
        processes.append(process)
        sockets.append(sock)
        for _ in range(200):
            if sock.exists():
                break
            if process.poll() is not None:
                self.fail(f"{name} exited before readiness")
            time.sleep(0.025)
        else:
            self.fail(f"{name} did not become ready")
        status, body = request(
            sock,
            "/database/write",
            {
                "instance_id": name,
                "statements": [
                    {
                        "sql": 'CREATE TABLE atoms(reference VARCHAR, "content.summary" VARCHAR)',
                        "parameters": [],
                    },
                    {
                        "sql": "INSERT INTO atoms VALUES (?, ?), (?, ?)",
                        "parameters": [
                            "EX-S-1",
                            "Declare Example",
                            "EX-T-1",
                            second,
                        ],
                    },
                ],
            },
            "fixture-grant",
        )
        self.assertEqual((status, body), (200, {"result": {"executed": 2}}))
