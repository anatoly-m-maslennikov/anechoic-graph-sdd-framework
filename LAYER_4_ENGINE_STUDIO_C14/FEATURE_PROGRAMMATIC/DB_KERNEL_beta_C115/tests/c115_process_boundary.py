"""Private process boundary cases for standalone C115 fixtures."""

import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

from test_process import request


def run_scoped_project_and_operations(self):
    token = "scoped-read-token-for-caller-c111"
    with tempfile.TemporaryDirectory(
        prefix="c115-", dir="/private/tmp"
    ) as tmp:
        root = Path(tmp)
        socket_path = root / "s"
        grant_file = root / "grants.json"
        grant_file.write_text(
            json.dumps(
                {
                    "instance_id": "project-a",
                    "grants": [
                        {
                            "component": "C111",
                            "token": token,
                            "operations": ["select"],
                        }
                    ],
                }
            )
        )
        grant_file.chmod(0o600)
        with subprocess.Popen(
            [
                os.environ["DB_KERNEL_BETA_BINARY"],
                str(root / "db"),
                str(socket_path),
                "project-a",
                str(grant_file),
                os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
            ]
        ) as process:
            try:
                for _ in range(100):
                    if socket_path.exists():
                        break
                    time.sleep(0.03)
                read = {"instance_id": "project-a", "sql": "SELECT 1"}
                status, reply = request(
                    socket_path,
                    "/database/read",
                    read,
                    token,
                    caller="C111",
                )
                self.assertEqual(
                    (status, reply["result"]["rows"]), (200, [[1]])
                )
                for caller in (None, "C21", "C46", "C45"):
                    self.assertEqual(
                        request(
                            socket_path,
                            "/database/read",
                            read,
                            token,
                            caller=caller,
                        )[0],
                        403,
                    )
                self.assertEqual(
                    request(
                        socket_path,
                        "/database/read",
                        read,
                        token + "x",
                        caller="C111",
                    )[0],
                    403,
                )
                self.assertEqual(
                    request(
                        socket_path,
                        "/database/read",
                        {**read, "instance_id": "project-b"},
                        token,
                        caller="C111",
                    )[0],
                    403,
                )
                for route in (
                    "write",
                    "atom-publication",
                    "startup-publication",
                    "rebuild-publication",
                ):
                    self.assertEqual(
                        request(
                            socket_path,
                            f"/database/{route}",
                            read,
                            token,
                            caller="C111",
                        )[0],
                        403,
                    )
            finally:
                process.terminate()


def run_unsafe_socket_is_rejected_before_database_open(self):
    with tempfile.TemporaryDirectory(
        prefix="an-db-beta-", dir="/private/tmp"
    ) as tmp:
        root = Path(tmp)
        grant = root / "grant"
        grant.write_text("private-test-grant", encoding="utf-8")
        grant.chmod(0o600)
        root.chmod(0o755)
        database = root / "project.duckdb"
        result = subprocess.run(
            [
                os.environ["DB_KERNEL_BETA_BINARY"],
                "--fixture-grant",
                str(database),
                str(root / "s"),
                "project-a",
                str(grant),
                os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
            ],
            capture_output=True,
            timeout=5,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(database.exists())


def run_missing_extension_does_not_start_the_server(self):
    with tempfile.TemporaryDirectory(
        prefix="an-db-beta-", dir="/private/tmp"
    ) as tmp:
        root = Path(tmp)
        grant = root / "grant"
        grant.write_text("private-test-grant", encoding="utf-8")
        grant.chmod(0o600)
        extensions = root / "empty-extensions"
        extensions.mkdir()
        result = subprocess.run(
            [
                os.environ["DB_KERNEL_BETA_BINARY"],
                "--fixture-grant",
                str(root / "project.duckdb"),
                str(root / "s"),
                "project-a",
                str(grant),
                str(extensions),
            ],
            capture_output=True,
            timeout=10,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((root / "s").exists())


def run_private_socket_and_transactions(self):
    with tempfile.TemporaryDirectory(
        prefix="an-db-beta-", dir="/private/tmp"
    ) as tmp:
        root = Path(tmp)
        socket_path = root / "s"
        grant = root / "grant"
        grant.write_text("private-test-grant", encoding="utf-8")
        grant.chmod(0o600)
        process = subprocess.Popen(
            [
                os.environ["DB_KERNEL_BETA_BINARY"],
                "--fixture-grant",
                str(root / "project.duckdb"),
                str(socket_path),
                "project-a",
                str(grant),
                os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
            ]
        )
        try:
            for _ in range(100):
                if socket_path.exists():
                    break
                if process.poll() is not None:
                    self.fail("Beta process exited before opening its socket")
                time.sleep(0.05)

            def write(
                statements, project="project-a", token="private-test-grant"
            ):
                return request(
                    socket_path,
                    "/database/write",
                    {"instance_id": project, "statements": statements},
                    token,
                )

            def read(sql, project="project-a"):
                return request(
                    socket_path,
                    "/database/read",
                    {"instance_id": project, "sql": sql},
                )

            def setup_database():
                statements = [
                    {
                        "sql": "CREATE TABLE facts(i INTEGER)",
                        "parameters": [],
                    },
                    {
                        "sql": "INSERT INTO facts VALUES (?)",
                        "parameters": [4],
                    },
                ]
                self.assertEqual(
                    write(statements), (200, {"result": {"executed": 2}})
                )
                self.assertEqual(
                    read("SELECT i FROM facts"),
                    (200, {"result": {"rows": [[4]]}}),
                )
                settings = read(
                    "SELECT current_setting('temp_directory'), current_setting('enable_external_access'), current_setting('autoinstall_known_extensions'), current_setting('autoload_known_extensions')"
                )[1]["result"]["rows"][0]
                self.assertEqual(
                    settings,
                    [
                        str(root / "project.duckdb.tmp"),
                        False,
                        False,
                        False,
                    ],
                )
                nested = [
                    {
                        "sql": "CREATE TABLE batches(ordinal BIGINT, payload VARCHAR)",
                        "parameters": [],
                    },
                    {
                        "sql": "INSERT INTO batches SELECT part.ordinal, part.payload FROM unnest(?::STRUCT(ordinal BIGINT, payload VARCHAR)[]) AS t(part)",
                        "parameters": [
                            [{"ordinal": 0, "payload": "standalone"}]
                        ],
                    },
                ]
                self.assertEqual(
                    write(nested), (200, {"result": {"executed": 2}})
                )
                self.assertEqual(
                    read("SELECT ordinal, payload FROM batches"),
                    (200, {"result": {"rows": [[0, "standalone"]]}}),
                )

                return statements

            statements = setup_database()

            def check_workbench_operations():
                status, body = request(
                    socket_path,
                    "/database",
                    {
                        "instance_id": "project-a",
                        "operation": "run",
                        "args": ["SELECT i FROM facts"],
                        "kwargs": {
                            "page_size": 1,
                            "result_delivery": "inline",
                        },
                    },
                )
                self.assertEqual(status, 200)
                result = body["result"]
                self.assertEqual(result["rows"], [[4]])
                status, body = request(
                    socket_path,
                    "/database",
                    {
                        "instance_id": "project-a",
                        "operation": "page",
                        "args": [result["query_id"], 0],
                        "kwargs": {
                            "page_size": 1,
                            "result_delivery": "inline",
                        },
                    },
                )
                self.assertEqual(
                    (status, body["result"]["rows"]), (200, [[4]])
                )
                status, body = request(
                    socket_path,
                    "/database",
                    {
                        "instance_id": "project-a",
                        "operation": "check",
                        "args": ["SELECT i FROM facts"],
                        "kwargs": {},
                    },
                )
                self.assertEqual(
                    (status, body),
                    (
                        200,
                        {
                            "result": {
                                "valid": True,
                                "column_count": 1,
                                "columns": [
                                    {
                                        "name": "i",
                                        "type": "INTEGER",
                                        "has_values": True,
                                    }
                                ],
                                "row_count": 1,
                            }
                        },
                    ),
                )
                _, checked = request(
                    socket_path,
                    "/database/read",
                    {
                        "instance_id": "project-a",
                        "sql": "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'workbench_results'",
                    },
                )
                self.assertEqual(checked["result"]["rows"], [[1]])
                _, rejected_check = request(
                    socket_path,
                    "/database",
                    {
                        "instance_id": "project-a",
                        "operation": "check",
                        "args": ["INSERT INTO facts VALUES (9)"],
                        "kwargs": {},
                    },
                )
                self.assertIn("error", rejected_check)
                self.assertEqual(
                    read("SELECT i FROM facts")[1]["result"]["rows"], [[4]]
                )

            check_workbench_operations()

            def check_transaction_guards():
                failed = [
                    {
                        "sql": "INSERT INTO facts VALUES (5)",
                        "parameters": [],
                    },
                    {
                        "sql": "INSERT INTO absent VALUES (6)",
                        "parameters": [],
                    },
                ]
                self.assertEqual(
                    write(failed),
                    (
                        400,
                        {
                            "error": {
                                "code": "query_error",
                                "message": "SQL batch failed",
                            }
                        },
                    ),
                )
                self.assertEqual(
                    read("SELECT i FROM facts")[1]["result"]["rows"], [[4]]
                )
                self.assertEqual(
                    read("SELECT i FROM facts", "project-b"),
                    (
                        200,
                        {
                            "error": {
                                "code": "query_error",
                                "message": "Invalid lifecycle SQL binding",
                            }
                        },
                    ),
                )
                self.assertEqual(
                    read("INSERT INTO facts VALUES (8); SELECT i FROM facts"),
                    (
                        200,
                        {
                            "error": {
                                "code": "query_error",
                                "message": "public SQL must contain exactly one native SELECT statement",
                            }
                        },
                    ),
                )
                self.assertIn(
                    "error",
                    read("SELECT * FROM read_csv('/etc/passwd')")[1],
                )
                self.assertEqual(
                    read("SELECT i FROM facts")[1]["result"]["rows"], [[4]]
                )
                self.assertEqual(write(statements, token="wrong")[0], 403)

            check_transaction_guards()

        finally:
            process.terminate()
            process.wait(timeout=5)
