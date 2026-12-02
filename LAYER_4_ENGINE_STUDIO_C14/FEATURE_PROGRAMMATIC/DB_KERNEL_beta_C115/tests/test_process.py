"""Exercise the standalone Beta process with C115-owned fixtures."""

import base64
import hashlib
import http.client
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import unittest


class UnixConnection(http.client.HTTPConnection):
    def __init__(self, path, timeout=3):
        super().__init__("private", timeout=timeout)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(str(self.path))


def raw_request(path, route, payload, grant=None, *, caller=None, timeout=3):
    connection = UnixConnection(path, timeout)
    headers = {"Content-Type": "application/json"}
    if caller is not None:
        headers["X-Anechoic-Component"] = caller
    if grant is not None:
        headers["Authorization"] = f"Bearer {grant}"
    try:
        connection.request("POST", route, payload, headers)
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def request(path, route, payload, grant=None, *, caller=None, timeout=3):
    status, body = raw_request(
        path, route, json.dumps(payload), grant, caller=caller, timeout=timeout
    )
    return status, json.loads(body)


class ProcessBoundary(unittest.TestCase):
    def test_scoped_project_and_operations(self):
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

    def test_unsafe_socket_is_rejected_before_database_open(self):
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

    def test_missing_extension_does_not_start_the_server(self):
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

    def test_private_socket_and_transactions(self):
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
                        self.fail(
                            "Beta process exited before opening its socket"
                        )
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
                        read(
                            "INSERT INTO facts VALUES (8); SELECT i FROM facts"
                        ),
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


SQL = (
    'SELECT reference, "content.summary" FROM atoms '
    "WHERE reference IN ('EX-S-1','EX-T-1') ORDER BY reference"
)
COLUMNS = [
    {"name": "reference", "type": "VARCHAR", "has_values": True},
    {"name": "content.summary", "type": "VARCHAR", "has_values": True},
]


class CapturedProjection(unittest.TestCase):
    def test_two_fixture_projects_and_transaction_recovery(self):  # noqa: C901 - sequential fixture protocol
        with tempfile.TemporaryDirectory(
            prefix="c115-fixture-", dir="/private/tmp"
        ) as tmp:
            root = Path(tmp)
            processes = []
            sockets = []
            try:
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
                    self.assertEqual(
                        (status, body), (200, {"result": {"executed": 2}})
                    )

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
                self.assertEqual(
                    update([change])[1], {"result": {"executed": 1}}
                )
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
                    self.assertEqual(
                        body["result"]["rows"], [["EX-T-1", expected]]
                    )
            finally:
                for process in processes:
                    process.terminate()
                for process in processes:
                    process.wait(timeout=5)


class WorkbenchParity(unittest.TestCase):
    def test_grid_delivery_bookmarks_and_retained_lifecycle(self):
        with tempfile.TemporaryDirectory(
            prefix="c115-options-", dir="/private/tmp"
        ) as tmp:
            root = Path(tmp)
            db, sock, grant = (
                root / "project.duckdb",
                root / "s",
                root / "grant",
            )
            grant.write_text("owned-grant", encoding="utf-8")
            grant.chmod(0o600)

            def launch():
                process = subprocess.Popen(
                    [
                        os.environ["DB_KERNEL_BETA_BINARY"],
                        "--fixture-grant",
                        str(db),
                        str(sock),
                        "workbench",
                        str(grant),
                        os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                    ],
                    env={**os.environ, "C115_RESULT_TTL_SECONDS": "1"},
                )
                self.addCleanup(stop, process)
                for _ in range(1000):
                    if sock.exists():
                        return process
                    if process.poll() is not None:
                        self.fail(
                            "Workbench fixture exited before socket readiness"
                        )
                    time.sleep(0.005)
                self.fail("Workbench fixture did not become ready")

            def stop(process):
                if process.poll() is None:
                    process.terminate()
                    process.wait(timeout=5)
                sock.unlink(missing_ok=True)

            def op(operation, args=(), **kwargs):
                status, response = request(
                    sock,
                    "/database",
                    {
                        "instance_id": "workbench",
                        "operation": operation,
                        "args": list(args),
                        "kwargs": kwargs,
                    },
                )
                self.assertEqual(status, 200)
                return response

            process = launch()
            sql = """SELECT grp AS x, n AS x, memo FROM (VALUES
                      ('Alpha', 1, '😀'), ('alpha', 2, NULL), ('Beta', 3, ''),
                      ('Alpha', 4, 'a,"b"'), (NULL, 5, 'last')
                     ) AS v(grp,n,memo) ORDER BY n"""
            result = op(
                "run",
                [sql],
                page_size=1,
                result_delivery="inline",
                save=True,
                name="Grid benchmark",
            )["result"]
            bookmark = result["saved_query_id"]
            self.assertIn("query_log", op("schema")["result"]["tables"])
            for _ in range(100):
                logs = op("interface_call", ["query_log_list", {"limit": 1}])[
                    "result"
                ]["items"]
                if logs:
                    break
                time.sleep(0.01)
            self.assertEqual(len(logs), 1)
            self.assertEqual(logs[0]["sql"], sql)
            self.assertEqual(logs[0]["outcome"], "success")
            self.assertEqual(
                op(
                    "interface_call",
                    ["query_log_get", {"log_id": logs[0]["log_id"]}],
                )["result"],
                logs[0],
            )
            self.assertNotIn("sql", result)
            self.assertEqual(
                [c["name"] for c in result["columns"]], ["x", "x", "memo"]
            )
            self.assertEqual(result["rows"], [["Alpha", 1, "😀"]])
            result_id = result["query_id"]
            self.assertEqual(op("pin", [result_id]), {"result": None})
            grid = {
                "filters": [
                    {"column": 0, "operator": "contains", "value": "aLp"}
                ],
                "group_by": {"column": 0, "direction": "asc"},
                "sort": [{"column": 1, "direction": "desc"}],
            }
            page = op(
                "page",
                [result_id, 0],
                page_size=2,
                result_delivery="inline",
                grid=grid,
            )["result"]
            self.assertEqual(
                page["rows"], [["Alpha", 4, 'a,"b"'], ["Alpha", 1, "😀"]]
            )
            self.assertEqual(page["groups"], [{"value": "Alpha", "count": 2}])
            self.assertEqual(
                (
                    page["row_count"],
                    page["source_row_count"],
                    page["has_more"],
                ),
                (3, 5, True),
            )
            self.assertIn(
                "error",
                op(
                    "page",
                    [result_id, 0],
                    result_delivery="inline",
                    grid={"sort": [{"column": 3, "direction": "asc"}]},
                ),
            )
            csv = op(
                "page",
                [result_id, 1],
                page_size=3,
                result_delivery="inline",
                result_format="csv",
            )["result"]
            self.assertEqual(
                csv["csv"],
                '"x","x","memo"\r\n"alpha","2",\r\n"Beta","3",""\r\n"Alpha","4","a,""b"""\r\n',
            )
            preview = op(
                "page",
                [result_id, 0],
                page_size=2,
                preview=0,
                result_delivery="inline",
            )["result"]
            self.assertEqual(
                (preview["rows"], preview["has_more"]), ([], True)
            )

            full = op("run", [sql], page_size=1, result_delivery="file")[
                "result"
            ]["result_file"]
            file = root / full["path"]
            self.assertEqual(full["row_count"], 5)
            self.assertEqual(
                json.loads(file.read_text())["rows"][-1], [None, 5, "last"]
            )
            self.assertEqual(file.stat().st_mode & 0o777, 0o600)
            exported = op(
                "page",
                [result_id, 2],
                page_size=1,
                result_delivery="file",
                result_format="csv",
            )["result"]["result_file"]
            self.assertEqual(
                (
                    exported["offset"],
                    exported["row_count"],
                    exported["has_more"],
                ),
                (2, 1, True),
            )
            self.assertEqual(
                (root / exported["path"]).read_bytes(),
                b'"x","x","memo"\r\n"Beta","3",""\r\n',
            )
            toon = op(
                "page",
                [result_id, 0],
                page_size=3,
                result_delivery="file",
                result_format="toon",
            )["result"]["result_file"]
            self.assertEqual(
                (root / toon["path"]).read_text(),
                'columns[3]: x,x,memo\nrows[3]:\n  - [3]: Alpha,1,😀\n  - [3]: alpha,2,null\n  - [3]: Beta,3,""',
            )

            self.assertEqual(
                op("check", ["SELECT '😀'", 10])["result"]["valid"], True
            )
            self.assertIn(
                "error", op("check", ["SELECT '😀'"], cursor_position=9)
            )
            self.assertIn(
                "error", op("check", ["SELECT 1; SELECT 2"], cursor_position=0)
            )
            decorated = op(
                "run",
                ["SELECT 'VIEW TABLE' AS label  VIEW   TABLE ;"],
                result_delivery="inline",
            )["result"]
            self.assertEqual(decorated["rows"], [["VIEW TABLE"]])
            self.assertIn(
                "error",
                op(
                    "run",
                    ["SELECT 1; SELECT 2 VIEW TABLE"],
                    result_delivery="inline",
                ),
            )
            scalars = op(
                "run",
                [
                    """SELECT -0.0120::DECIMAL(8,4) AS money, DATE '2026-12-02' AS day,
                TIME '01:02:03.12' AS clock, TIMESTAMP '2026-12-02 01:02:03.12' AS stamp,
                unhex('0041ff') AS bytes, 9223372036854775808::HUGEINT AS big, 'a' || chr(0) || 'b' AS text"""
                ],
                result_delivery="inline",
            )["result"]
            self.assertEqual(
                [c["type"] for c in scalars["columns"]],
                [
                    "DECIMAL(8,4)",
                    "DATE",
                    "TIME",
                    "TIMESTAMP",
                    "BLOB",
                    "HUGEINT",
                    "VARCHAR",
                ],
            )
            self.assertEqual(
                scalars["rows"],
                [
                    [
                        "-0.0120",
                        "2026-12-02",
                        "01:02:03.120000",
                        "2026-12-02T01:02:03.120000",
                        "base64:AEH/",
                        "9223372036854775808",
                        "a\0b",
                    ]
                ],
            )

            nested = op(
                "run",
                [
                    """SELECT [9223372036854775808::HUGEINT, NULL] AS numbers,
                {'name': 'sample', 'with space': 2} AS named, [1,2]::INTEGER[2] AS arr,
                map(['x'], [[1,2]]) AS entries, '{}'::JSON AS j"""
                ],
                result_delivery="inline",
            )["result"]
            self.assertEqual(
                [c["type"] for c in nested["columns"]],
                [
                    "HUGEINT[]",
                    'STRUCT("name" VARCHAR, "with space" INTEGER)',
                    "INTEGER[2]",
                    "MAP(VARCHAR, INTEGER[])",
                    "JSON",
                ],
            )
            self.assertEqual(
                nested["rows"],
                [
                    [
                        ["9223372036854775808", None],
                        {"name": "sample", "with space": 2},
                        [1, 2],
                        {"x": [1, 2]},
                        "{}",
                    ]
                ],
            )
            self.assertIn(
                "error",
                op(
                    "run",
                    ["SELECT map([1],[2]) AS unsupported"],
                    result_delivery="inline",
                ),
            )
            large = op(
                "run",
                [
                    "SELECT i, ['row', i::VARCHAR] AS cells FROM range(2200) r(i) ORDER BY i"
                ],
                result_delivery="file",
            )["result"]["result_file"]
            self.assertEqual(
                json.loads((root / large["path"]).read_text())["rows"][-1],
                [2199, ["row", "2199"]],
            )

            view = op("save_view", ["SELECT 2"], name="Fixture View")["result"]
            self.assertEqual(view["kind"], "view")
            self.assertEqual(
                op("load", ["https://workbench.invalid/?query=" + bookmark])[
                    "result"
                ]["sql"],
                sql,
            )
            self.assertEqual(
                {
                    item["saved_query_id"]
                    for item in op("saved_list", limit=2)["result"]["items"]
                },
                {bookmark, view["saved_query_id"]},
            )

            export_root = root / ".anechoic_tmp"
            shutil.move(export_root, root / "archived-export")
            foreign = root / "unrelated"
            foreign.mkdir()
            export_root.symlink_to(foreign, target_is_directory=True)
            partial = op("run", ["SELECT 5 AS n"], result_delivery="file")[
                "result"
            ]
            self.assertEqual(partial["outcome"], "partial")
            self.assertEqual(list(foreign.iterdir()), [])
            self.assertEqual(
                op("page", [partial["query_id"], 0], result_delivery="inline")[
                    "result"
                ]["rows"],
                [[5]],
            )
            time.sleep(1.05)
            self.assertEqual(
                op("page", [result_id, 0], result_delivery="inline")["result"][
                    "row_count"
                ],
                5,
            )
            self.assertEqual(op("unpin", [result_id]), {"result": None})
            self.assertIn(
                "error", op("page", [result_id, 0], result_delivery="inline")
            )

            orphan = op("run", ["SELECT 9"], result_delivery="inline")[
                "result"
            ]["query_id"]
            stop(process)
            process = launch()
            self.assertEqual(op("load", [bookmark])["result"]["sql"], sql)
            status, reply = request(
                sock,
                "/database/read",
                {
                    "instance_id": "workbench",
                    "sql": f"SELECT * FROM workbench_results.query_{orphan}",
                },
            )
            self.assertEqual(status, 200)
            self.assertIn("error", reply)
            stop(process)


class WorkspaceParity(unittest.TestCase):
    def test_workspace_revisions_results_and_restart(self):  # noqa: C901 - sequential fixture protocol
        with tempfile.TemporaryDirectory(
            prefix="c115-workspace-", dir="/private/tmp"
        ) as tmp:
            root = Path(tmp)
            db, sock, grant = (
                root / "workspace.duckdb",
                root / "s",
                root / "grant",
            )
            grant.write_text("owned-grant", encoding="utf-8")
            grant.chmod(0o600)
            process = None

            def start():
                child = subprocess.Popen(
                    [
                        os.environ["DB_KERNEL_BETA_BINARY"],
                        "--fixture-grant",
                        str(db),
                        str(sock),
                        "workspace-test",
                        str(grant),
                        os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                    ]
                )
                for _ in range(1000):
                    if child.poll() is not None:
                        self.fail("workspace fixture exited")
                    if sock.exists():
                        return child
                    time.sleep(0.005)
                child.kill()
                child.wait(timeout=5)
                self.fail("workspace fixture did not become ready")

            def stop(child):
                child.terminate()
                child.wait(timeout=5)
                sock.unlink(missing_ok=True)

            def interface(op, **args):
                status, body = request(
                    sock,
                    "/database",
                    {
                        "instance_id": "workspace-test",
                        "operation": "interface_call",
                        "args": [op, args],
                        "kwargs": {},
                    },
                )
                self.assertEqual(status, 200)
                return body

            try:
                process = start()
                self.assertEqual(
                    interface("workspace_list"), {"result": {"items": []}}
                )
                workspace = interface("workspace_open", session_id="alpha")[
                    "result"
                ]
                view = workspace["active_view_id"]
                self.assertEqual(
                    workspace,
                    {
                        "workspace_id": "alpha",
                        "project_root": str(root),
                        "active_view_id": view,
                        "views": [
                            {
                                "id": view,
                                "sql": "",
                                "cursor_position": 0,
                                "revision": 0,
                            }
                        ],
                    },
                )
                self.assertEqual(
                    interface("workspace_open", session_id="alpha")["result"],
                    workspace,
                )
                other = interface("workspace_open", session_id="beta")[
                    "result"
                ]
                self.assertNotEqual(other["active_view_id"], view)
                self.assertIn(
                    "error",
                    interface("view_get", workspace_id="beta", view_id=view),
                )
                self.assertIn(
                    "error",
                    interface(
                        "view_remove", workspace_id="alpha", view_id=view
                    ),
                )
                refs = {"workspace_id": "alpha", "view_id": view}

                race = threading.Barrier(2)
                responses = [None, None]

                def update(index):
                    race.wait(timeout=5)
                    responses[index] = interface(
                        "view_update",
                        **refs,
                        expected_revision=0,
                        sql=f"SELECT {index + 1} AS n",
                    )

                writers = [
                    threading.Thread(target=update, args=(i,))
                    for i in range(2)
                ]
                for writer in writers:
                    writer.start()
                for writer in writers:
                    writer.join(timeout=5)
                self.assertEqual(
                    sum("result" in r for r in responses), 1, responses
                )
                self.assertEqual(
                    sum(
                        r.get("error", {}).get("message")
                        == "expected_revision does not match"
                        for r in responses
                    ),
                    1,
                    responses,
                )
                sql = "SELECT i FROM range(4) t(i) ORDER BY i"
                updated = interface(
                    "view_update",
                    **refs,
                    expected_revision=1,
                    sql=sql,
                    cursor_position=7,
                )
                self.assertEqual(updated["result"]["revision"], 2)
                self.assertEqual(
                    interface("view_check", **refs)["result"]["valid"], True
                )
                self.assertIn(
                    "error",
                    interface("view_fetch", **refs, result_delivery="inline"),
                )
                run = interface(
                    "view_run",
                    **refs,
                    preview=3,
                    save=True,
                    name="Fixture bookmark",
                )["result"]
                self.assertEqual(
                    (run["status"], run["row_count"], run["revision"]),
                    ("success", 3, 2),
                )
                self.assertNotIn("rows", run)
                query_id = run["query_id"]
                paged = interface(
                    "view_fetch",
                    **refs,
                    offset=1,
                    page_size=1,
                    result_delivery="inline",
                )["result"]
                self.assertEqual(
                    (paged["query_id"], paged["rows"]), (query_id, [[1]])
                )
                renamed = interface("view_rename", **refs, name="Numbers")[
                    "result"
                ]
                self.assertEqual(renamed["result"]["query_id"], query_id)
                dup = interface("view_duplicate", **refs)["result"]
                duplicated = dup["view_id"]
                self.assertEqual(dup["views"][1]["name"], "Numbers(1)")
                self.assertNotIn("result", dup["views"][1])
                self.assertEqual(dup["views"][1]["sql"], sql)
                created = interface(
                    "view_create",
                    workspace_id="alpha",
                    position="first",
                    name="First",
                )["result"]["view_id"]
                self.assertEqual(
                    interface("view_list", workspace_id="alpha")["result"][
                        "views"
                    ][0]["id"],
                    created,
                )
                self.assertNotIn(
                    "sql",
                    interface("view_list", workspace_id="alpha")["result"][
                        "views"
                    ][0],
                )
                self.assertEqual(
                    interface("view_focus", **refs)["result"][
                        "active_view_id"
                    ],
                    view,
                )
                saved = interface("view_save", **refs)["result"]
                self.assertEqual(
                    (saved["kind"], saved["sql"], saved["name"]),
                    ("view", sql, "Numbers"),
                )
                self.assertIn(
                    "result",
                    interface(
                        "view_remove", workspace_id="alpha", view_id=created
                    ),
                )
                rerun = interface("view_run", **refs)["result"]
                self.assertNotEqual(rerun["query_id"], query_id)
                status, prior = request(
                    sock,
                    "/database",
                    {
                        "instance_id": "workspace-test",
                        "operation": "page",
                        "args": [query_id, 0],
                        "kwargs": {"result_delivery": "inline"},
                    },
                )
                self.assertIn("error", prior)
                interface(
                    "view_update",
                    **refs,
                    expected_revision=2,
                    sql="SELECT FROM",
                )
                failed = interface("view_run", **refs)["result"]
                self.assertEqual(
                    (failed["status"], failed["query_id"]), ("failed", None)
                )
                self.assertIn(
                    "error",
                    interface("view_fetch", **refs, result_delivery="inline"),
                )

                stop(process)
                process = start()
                persisted = interface("workspace_get", workspace_id="alpha")[
                    "result"
                ]
                self.assertEqual(persisted["active_view_id"], view)
                self.assertEqual(
                    [item["id"] for item in persisted["views"]],
                    [view, duplicated],
                )
                self.assertEqual(persisted["views"][0]["sql"], "SELECT FROM")
                self.assertNotIn("result", persisted["views"][0])
                self.assertEqual(
                    interface("workspace_list")["result"]["items"],
                    [{"workspace_id": "alpha"}, {"workspace_id": "beta"}],
                )
            finally:
                if process is not None:
                    stop(process)


class HistoricalProjectionReplay(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_HISTORICAL_PROJECTION_CONTROL"),
        "no independent historical Python projection control",
    )
    def test_independent_projection_counts_and_revision_rows(self):
        control = Path(os.environ["C115_HISTORICAL_PROJECTION_CONTROL"])
        expected = {
            "row-parity.json": "3646cd1b6d6a7e0f820e10f7b6ead9f3db7e51450fffa7b5e57b3c9ff9e4b5d0",
            "python-load.duckdb": "534af6acbf4f420f58c2ecdb9c74d48b6d06d10454d694dc99acc6e5921422a4",
            "python-load.duckdb.wal": "9e4aeb9731269440d0d306ccc0dbca1fed07ea60105ddc0223fc93649c88170a",
            "python-skip.duckdb": "96f2cdbc69d698098866696825dffc9d3cd45872a1be3482bd1cc8e5e856b5e4",
            "python-skip.duckdb.wal": "a03511b7b64e9d1c962c7349cb13f84f71f38a2e9c5a46f30393df3f1a46bea7",
        }

        def digest(path):
            with path.open("rb") as file:
                return hashlib.file_digest(file, "sha256").hexdigest()

        def verify():
            self.assertEqual(
                {name: digest(control / name) for name in expected}, expected
            )

        def literal(text):
            return "'" + text.replace("'", "''") + "'"

        verify()
        capture = json.loads((control / "row-parity.json").read_text())
        observed = []
        for mode in capture["modes"]:
            name = f"python-{mode['mode']}.duckdb"
            with tempfile.TemporaryDirectory(
                prefix="c115-proj-", dir="/private/tmp"
            ) as tmp:
                root = Path(tmp)
                db, sock, grant = (
                    root / "projection.duckdb",
                    root / "s",
                    root / "grant",
                )
                shutil.copyfile(control / name, db)
                wal = Path(str(db) + ".wal")
                shutil.copyfile(control / (name + ".wal"), wal)
                self.assertEqual(
                    (digest(db), digest(wal)),
                    (expected[name], expected[name + ".wal"]),
                )
                grant.write_text("owned-fixture-grant")
                grant.chmod(0o600)
                launched = time.perf_counter_ns()
                process = subprocess.Popen(
                    [
                        os.environ["DB_KERNEL_BETA_BINARY"],
                        "--fixture-grant",
                        str(db),
                        str(sock),
                        "historical-projection",
                        str(grant),
                        os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                    ]
                )
                try:
                    for _ in range(2000):
                        if process.poll() is not None:
                            self.fail(f"{name} copy failed to start")
                        if sock.exists():
                            break
                        time.sleep(0.005)
                    else:
                        self.fail(f"{name} copy did not become ready")
                    startup_ns = time.perf_counter_ns() - launched

                    def read(sql):
                        status, response = request(
                            sock,
                            "/database/read",
                            {
                                "instance_id": "historical-projection",
                                "sql": sql,
                            },
                        )
                        self.assertEqual(status, 200)
                        self.assertIn("result", response)
                        return response["result"]["rows"]

                    rows = mode["python_only"] + [
                        {"path": row[0], "python": row[1:]}
                        for row in mode["discarded_benchmark_fixture"]
                    ]
                    paths = ",".join(literal(row["path"]) for row in rows)
                    path_sql = "concat_ws('/', nullif(a.relative_path, ''), a.filename)"
                    count = read("SELECT count(*) FROM atoms")[0][0]
                    self.assertEqual(
                        count,
                        mode["counts"]["python"]
                        + len(mode["discarded_benchmark_fixture"]),
                    )
                    selected = read(f"""SELECT {path_sql}, a.reference, r.stable_ref, r.exact_ref,
                        a."header.state.status", a."header.state.version"
                        FROM atoms a JOIN mrt_atom_references r USING (reference)
                        WHERE {path_sql} IN ({paths}) ORDER BY 1""")
                    self.assertEqual(
                        selected,
                        sorted([row["path"], *row["python"]] for row in rows),
                    )
                    observed.append(
                        {
                            "mode": mode["mode"],
                            "checkpoint_sha256": expected[name],
                            "wal_sha256": expected[name + ".wal"],
                            "startup_ns": startup_ns,
                            "source_rows": count,
                            "matched_revision_rows": len(selected),
                        }
                    )
                finally:
                    process.terminate()
                    process.wait(timeout=5)
        verify()
        print(
            "C115_HISTORICAL_PROJECTION="
            + json.dumps(
                {
                    "snapshot": capture["snapshot"],
                    "source_comparison_sha256": expected["row-parity.json"],
                    "observed": observed,
                    "limits": "historical Python projected SQL reads on recovered copies",
                },
                sort_keys=True,
            ),
            flush=True,
        )


class FrozenProjectProbe(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_FROZEN_DB"), "no frozen database supplied"
    )
    def test_disposable_copy_of_frozen_database(self):  # noqa: C901 - sequential fixture protocol
        source = Path(os.environ["C115_FROZEN_DB"])
        expected = os.environ["C115_FROZEN_DB_SHA256"]
        sql = os.environ["C115_FROZEN_SQL"]

        def digest(path):
            with path.open("rb") as file:
                return hashlib.file_digest(file, "sha256").hexdigest()

        self.assertFalse(
            Path(str(source) + ".wal").exists(),
            "checkpoint the source database first",
        )
        self.assertEqual(digest(source), expected)
        with tempfile.TemporaryDirectory(
            prefix="c115-frozen-", dir="/private/tmp"
        ) as tmp:
            root = Path(tmp)
            database, sock, grant = (
                root / "project.duckdb",
                root / "s",
                root / "grant",
            )
            shutil.copyfile(source, database)
            self.assertEqual(digest(database), expected)
            grant.write_text("disposable-fixture-grant", encoding="utf-8")
            grant.chmod(0o600)
            started = time.perf_counter_ns()
            process = subprocess.Popen(
                [
                    os.environ["DB_KERNEL_BETA_BINARY"],
                    "--fixture-grant",
                    str(database),
                    str(sock),
                    "frozen",
                    str(grant),
                    os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                ]
            )
            try:
                for _ in range(400):
                    if sock.exists():
                        break
                    if process.poll() is not None:
                        self.fail(
                            "frozen database process exited before readiness"
                        )
                    time.sleep(0.025)
                else:
                    self.fail("frozen database process did not become ready")
                ready = time.perf_counter_ns()
                barrier = threading.Barrier(3)
                observations = [None, None]

                def run(index):
                    try:
                        barrier.wait(timeout=10)
                        start = time.perf_counter_ns()
                        response = request(
                            sock,
                            "/database",
                            {
                                "instance_id": "frozen",
                                "operation": "run",
                                "args": [sql],
                                "kwargs": {
                                    "page_size": 1,
                                    "result_delivery": "inline",
                                },
                            },
                        )
                        observations[index] = {
                            "elapsed_ns": time.perf_counter_ns() - start,
                            "status": response[0],
                            "body": response[1],
                        }
                    except Exception as error:
                        observations[index] = {"failure": repr(error)}

                threads = [
                    threading.Thread(target=run, args=(index,))
                    for index in range(2)
                ]
                for thread in threads:
                    thread.start()
                barrier.wait(timeout=10)
                for thread in threads:
                    thread.join(timeout=15)
                self.assertTrue(
                    all(not thread.is_alive() for thread in threads)
                )
                for observation in observations:
                    self.assertIsNotNone(observation)
                    self.assertEqual(
                        observation.get("status"), 200, observation
                    )
                    self.assertIn("result", observation["body"])
                self.assertNotEqual(
                    observations[0]["body"]["result"]["query_id"],
                    observations[1]["body"]["result"]["query_id"],
                )
                pages = []
                for observation in observations:
                    result = observation["body"]["result"]
                    before = time.perf_counter_ns()
                    status, body = request(
                        sock,
                        "/database",
                        {
                            "instance_id": "frozen",
                            "operation": "page",
                            "args": [result["query_id"], 1],
                            "kwargs": {
                                "page_size": 1,
                                "result_delivery": "inline",
                            },
                        },
                    )
                    pages.append(
                        {
                            "elapsed_ns": time.perf_counter_ns() - before,
                            "status": status,
                            "body": body,
                        }
                    )
                    self.assertEqual(status, 200)
                    self.assertIn("result", body)
                before = time.perf_counter_ns()
                status, body = request(
                    sock,
                    "/database",
                    {
                        "instance_id": "frozen",
                        "operation": "check",
                        "args": [sql],
                        "kwargs": {},
                    },
                )
                check = {
                    "elapsed_ns": time.perf_counter_ns() - before,
                    "status": status,
                    "body": body,
                }
                self.assertEqual(status, 200)
                self.assertIn("result", body)
                print(
                    "C115_FROZEN_EVIDENCE="
                    + json.dumps(
                        {
                            "database_sha256": expected,
                            "binary_sha256": digest(
                                Path(os.environ["DB_KERNEL_BETA_BINARY"])
                            ),
                            "sql": sql,
                            "startup_ns": ready - started,
                            "runs": observations,
                            "pages": pages,
                            "check": check,
                            "limitations": "one sample; client concurrency does not prove server overlap",
                        },
                        sort_keys=True,
                    ),
                    flush=True,
                )
            finally:
                process.terminate()
                process.wait(timeout=5)
        self.assertEqual(digest(source), expected)


class FrozenTiming(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_TIMING"), "timing run not requested"
    )
    def test_repeat_private_snapshot_timings(self):  # noqa: C901 - sequential fixture protocol
        source = Path(os.environ["C115_FROZEN_DB"])
        binary = Path(os.environ["DB_KERNEL_BETA_BINARY"])

        def digest(path):
            with path.open("rb") as file:
                return hashlib.file_digest(file, "sha256").hexdigest()

        expected = os.environ["C115_FROZEN_DB_SHA256"]
        self.assertEqual(digest(source), expected)
        self.assertFalse(Path(str(source) + ".wal").exists())
        sql = os.environ["C115_FROZEN_SQL"]
        samples = []
        for sample in range(5):
            with tempfile.TemporaryDirectory(
                prefix="c115-timing-", dir="/private/tmp"
            ) as tmp:
                root = Path(tmp)
                db, sock, grant = (
                    root / "project.duckdb",
                    root / "s",
                    root / "grant",
                )
                shutil.copyfile(source, db)
                self.assertEqual(digest(db), expected)
                grant.write_text("disposable-fixture-grant", encoding="utf-8")
                grant.chmod(0o600)
                start = time.perf_counter_ns()
                process = subprocess.Popen(
                    [
                        str(binary),
                        "--fixture-grant",
                        str(db),
                        str(sock),
                        "frozen",
                        str(grant),
                        os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                    ]
                )
                try:
                    for _ in range(400):
                        if sock.exists():
                            break
                        if process.poll() is not None:
                            self.fail("timing process exited before readiness")
                        time.sleep(0.005)
                    else:
                        self.fail("timing process did not become ready")
                    startup = time.perf_counter_ns() - start
                    records = [None, None]
                    barrier = threading.Barrier(3)

                    def timed(label, route, payload):
                        before = time.perf_counter_ns()
                        status, body = request(sock, route, payload)
                        return {
                            "label": label,
                            "route": route,
                            "request_json": payload,
                            "status": status,
                            "response_json": body,
                            "elapsed_ns": time.perf_counter_ns() - before,
                        }

                    def read(index):
                        try:
                            barrier.wait(timeout=10)
                            records[index] = timed(
                                f"read-{index + 1}",
                                "/database/read",
                                {"instance_id": "frozen", "sql": sql},
                            )
                        except Exception as error:
                            records[index] = {"failure": repr(error)}

                    threads = [
                        threading.Thread(target=read, args=(index,))
                        for index in range(2)
                    ]
                    for thread in threads:
                        thread.start()
                    barrier.wait(timeout=10)
                    for thread in threads:
                        thread.join(timeout=15)
                    self.assertTrue(
                        all(not thread.is_alive() for thread in threads)
                    )
                    for record in records:
                        self.assertEqual(record.get("status"), 200, record)
                        self.assertEqual(
                            record["response_json"]["result"]["rows"],
                            [["AN-S-1", "Example"], ["AN-S-2", "Link"]],
                        )

                    def operation(name, args, kwargs):
                        return {
                            "instance_id": "frozen",
                            "operation": name,
                            "args": args,
                            "kwargs": kwargs,
                        }

                    run = timed(
                        "run",
                        "/database",
                        operation(
                            "run",
                            [sql],
                            {"page_size": 1, "result_delivery": "inline"},
                        ),
                    )
                    self.assertEqual(run["status"], 200)
                    self.assertEqual(
                        run["response_json"]["result"]["rows"],
                        [["AN-S-1", "Example"]],
                    )
                    query_id = run["response_json"]["result"]["query_id"]
                    page = timed(
                        "page",
                        "/database",
                        operation(
                            "page",
                            [query_id, 1],
                            {"page_size": 1, "result_delivery": "inline"},
                        ),
                    )
                    self.assertEqual(
                        page["response_json"]["result"]["rows"],
                        [["AN-S-2", "Link"]],
                    )
                    check = timed(
                        "check", "/database", operation("check", [sql], {})
                    )
                    self.assertTrue(check["response_json"]["result"]["valid"])
                    records.extend([run, page, check])
                    samples.append(
                        {
                            "sample": sample + 1,
                            "startup_elapsed_ns": startup,
                            "snapshot_sha256_before_open": expected,
                            "records": records,
                        }
                    )
                finally:
                    process.terminate()
                    process.wait(timeout=5)
        self.assertEqual(digest(source), expected)
        print(
            "C115_TIMING_EVIDENCE="
            + json.dumps(
                {
                    "database_sha256": expected,
                    "binary_sha256": digest(binary),
                    "samples": samples,
                    "limits": "five sequential fresh copies; socket readiness startup includes subprocess; clients start together but overlap is not asserted",
                },
                sort_keys=True,
            ),
            flush=True,
        )


class FrozenWireReplay(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_CURRENT_WIRE"), "no Current wire capture supplied"
    )
    def test_replay_captured_wire_on_private_copy(self):  # noqa: C901 - sequential fixture protocol
        source = Path(os.environ["C115_FROZEN_DB"])
        capture_path = Path(os.environ["C115_CURRENT_WIRE"])

        def digest(path):
            with path.open("rb") as file:
                return hashlib.file_digest(file, "sha256").hexdigest()

        expected_hash = os.environ["C115_FROZEN_DB_SHA256"]
        self.assertEqual(digest(source), expected_hash)
        self.assertEqual(
            digest(capture_path), os.environ["C115_CURRENT_WIRE_SHA256"]
        )
        self.assertFalse(Path(str(source) + ".wal").exists())
        captured = json.loads(capture_path.read_text(encoding="utf-8"))
        records = []
        differences = []
        current_instance = next(
            row["request_json"]["instance_id"]
            for row in captured
            if row["label"] == "read-1"
        )
        current_ids, beta_ids = {}, {}

        def normalize(body, ids):
            if "result" not in body:
                return body
            result = dict(body["result"])
            if "query_id" in result:
                result["query_id"] = ids[result["query_id"]]
            if "result_ids" in result:
                replacement_ids = result["result_ids"]
                self.assertEqual(
                    len(set(replacement_ids.values())), len(replacement_ids)
                )
                for new in replacement_ids.values():
                    self.assertRegex(new, r"^[a-f0-9]{32}$")
                    self.assertNotIn(new, ids)
                result["result_ids"] = {
                    ids[old]: f"replacement:{ids[old]}"
                    for old in replacement_ids
                }
            return {"result": result}

        with tempfile.TemporaryDirectory(
            prefix="c115-wire-", dir="/private/tmp"
        ) as tmp:
            root = Path(tmp)
            db, sock, grant = (
                root / "project.duckdb",
                root / "s",
                root / "grant",
            )
            shutil.copyfile(source, db)
            self.assertEqual(digest(db), expected_hash)
            grant.write_text("disposable-fixture-grant", encoding="utf-8")
            grant.chmod(0o600)
            launched = time.perf_counter_ns()
            process = subprocess.Popen(
                [
                    os.environ["DB_KERNEL_BETA_BINARY"],
                    "--fixture-grant",
                    str(db),
                    str(sock),
                    "frozen",
                    str(grant),
                    os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                ]
            )
            try:
                for _ in range(2000):
                    if sock.exists():
                        break
                    if process.poll() is not None:
                        self.fail("wire replay exited before readiness")
                    time.sleep(0.005)
                else:
                    self.fail("wire replay did not become ready")
                startup_ns = time.perf_counter_ns() - launched
                staged = None
                for reference in captured:
                    label = reference["label"]
                    payload = json.loads(json.dumps(reference["request_json"]))
                    if payload.get("instance_id") == current_instance:
                        payload["instance_id"] = "frozen"
                    if label == "page":
                        current_id = current_ids[payload["args"][0]]
                        payload["args"][0] = next(
                            q
                            for q, name in beta_ids.items()
                            if name == current_id
                        )
                    if label == "incremental-rebuild" and os.environ.get(
                        "C115_REBUILD_ARTIFACT"
                    ):
                        artifact = Path(os.environ["C115_REBUILD_ARTIFACT"])
                        stream_path = artifact / "upload-stream.bin"
                        submission_path = artifact / "submission.json"
                        manifest = artifact / "sha256.txt"
                        self.assertEqual(
                            digest(manifest),
                            os.environ["C115_REBUILD_MANIFEST_SHA256"],
                        )
                        for line in manifest.read_text(
                            encoding="utf-8"
                        ).splitlines():
                            expected_file_hash, name = line.split("  ", 1)
                            if name.startswith("source-after-edit/"):
                                path = Path(name)
                                self.assertNotIn("..", path.parts)
                                self.assertEqual(
                                    digest(artifact / path), expected_file_hash
                                )
                        self.assertEqual(
                            digest(stream_path),
                            os.environ["C115_REBUILD_STREAM_SHA256"],
                        )
                        self.assertEqual(
                            digest(submission_path),
                            os.environ["C115_REBUILD_SUBMISSION_SHA256"],
                        )
                        submission = json.loads(
                            submission_path.read_text(encoding="utf-8")
                        )
                        old_root = str(Path(submission["model_pin"][0]).parent)
                        new_root = str(root / "source")
                        shutil.copytree(
                            artifact / "source-after-edit", new_root
                        )
                        stream = stream_path.read_bytes().replace(
                            old_root.encode(), new_root.encode()
                        )
                        submission["instance_id"] = "frozen"
                        submission["model_pin"][0] = submission["model_pin"][
                            0
                        ].replace(old_root, new_root, 1)
                        generation = payload["generation"]
                        statements = [
                            {
                                "sql": "CREATE SCHEMA IF NOT EXISTS stg",
                                "parameters": [],
                            },
                            {
                                "sql": "CREATE SCHEMA IF NOT EXISTS ops",
                                "parameters": [],
                            },
                            {
                                "sql": "CREATE TABLE IF NOT EXISTS stg.capture_parts (generation UUID NOT NULL, ordinal BIGINT NOT NULL CHECK (ordinal >= 0), payload BLOB NOT NULL, PRIMARY KEY (generation, ordinal))",
                                "parameters": [],
                            },
                            {
                                "sql": "CREATE TABLE IF NOT EXISTS ops.capture_uploads (generation UUID PRIMARY KEY, part_count BIGINT NOT NULL CHECK (part_count >= 0), submission VARCHAR NOT NULL)",
                                "parameters": [],
                            },
                            {
                                "sql": "INSERT INTO stg.capture_parts VALUES (?::UUID, 0, from_base64(?))",
                                "parameters": [
                                    generation,
                                    base64.b64encode(stream).decode("ascii"),
                                ],
                            },
                            {
                                "sql": "INSERT INTO ops.capture_uploads VALUES (?::UUID, 1, ?)",
                                "parameters": [
                                    generation,
                                    json.dumps(
                                        submission, separators=(",", ":")
                                    ),
                                ],
                            },
                        ]
                        stage_started = time.perf_counter_ns()
                        staged_status, staged_body = request(
                            sock,
                            "/database/write",
                            {
                                "instance_id": "frozen",
                                "statements": statements,
                            },
                            "disposable-fixture-grant",
                        )
                        staged = {
                            "elapsed_ns": time.perf_counter_ns()
                            - stage_started,
                            "status": staged_status,
                            "body": staged_body,
                            "original_stream_sha256": digest(stream_path),
                            "rebound_stream_sha256": hashlib.sha256(
                                stream
                            ).hexdigest(),
                        }
                        self.assertEqual(staged_status, 200, staged_body)
                        self.assertEqual(
                            staged_body,
                            {"result": {"executed": len(statements)}},
                        )
                    start = time.perf_counter_ns()
                    status, body = request(
                        sock,
                        reference["route"],
                        payload,
                        "disposable-fixture-grant"
                        if reference["route"]
                        in {"/database/write", "/database/rebuild-publication"}
                        else None,
                    )
                    elapsed = time.perf_counter_ns() - start
                    if label in {"run", "graph-run"}:
                        current_ids[
                            reference["response_json"]["result"]["query_id"]
                        ] = label
                        if "result" in body:
                            beta_id = body["result"]["query_id"]
                            self.assertRegex(beta_id, r"^[a-f0-9]{32}$")
                            self.assertNotIn(beta_id, beta_ids)
                            beta_ids[beta_id] = label
                    same = status == reference["status"] and normalize(
                        body, beta_ids
                    ) == normalize(reference["response_json"], current_ids)
                    records.append(
                        {
                            "label": label,
                            "status": status,
                            "body": body,
                            "elapsed_ns": elapsed,
                            "same_as_current": same,
                        }
                    )
                    if not same:
                        differences.append(label)
                print(
                    "C115_WIRE_REPLAY="
                    + json.dumps(
                        {
                            "database_sha256": expected_hash,
                            "current_wire_sha256": digest(capture_path),
                            "binary_sha256": digest(
                                Path(os.environ["DB_KERNEL_BETA_BINARY"])
                            ),
                            "records": records,
                            "staged_rebuild": staged,
                            "startup_elapsed_ns": startup_ns,
                            "limits": "sequential replay; connection-local catalog parity not established",
                        },
                        sort_keys=True,
                    ),
                    flush=True,
                )
            finally:
                process.terminate()
                process.wait(timeout=5)
        self.assertEqual(digest(source), expected_hash)
        self.assertEqual(
            differences, [], "wire differences: " + ", ".join(differences)
        )


class FrozenAtomPublicationReplay(unittest.TestCase):
    @unittest.skipUnless(
        os.environ.get("C115_ATOM_PACKET"),
        "no Current Atom publication packet supplied",
    )
    def test_ordered_mutations(self):  # noqa: C901 - sequential fixture protocol
        packet = Path(os.environ["C115_ATOM_PACKET"])
        ledger = packet / "sha256.txt"

        def digest(path):
            with path.open("rb") as handle:
                return hashlib.file_digest(handle, "sha256").hexdigest()

        ledger_hash = os.environ["C115_ATOM_PACKET_SHA256"]
        self.assertEqual(digest(ledger), ledger_hash)
        hashes = {}
        for line in ledger.read_text().splitlines():
            expected, name = line.split("  ", 1)
            path = Path(name)
            self.assertFalse(path.is_absolute() or ".." in path.parts)
            hashes[path.as_posix()] = expected

        def pinned(name):
            path = packet / name
            self.assertEqual(digest(path), hashes[Path(name).as_posix()])
            return path

        manifest = json.loads(pinned("manifest.json").read_text())
        cases = manifest["ordered_cases"]
        self.assertEqual(
            [case["case"] for case in cases],
            ["01-archive", "02-duplicate", "03-recovery", "04-relation"],
        )
        startup = manifest.get("startup")
        if "provider_identity" in manifest:
            name = manifest["provider_identity"]
            self.assertEqual(
                hashes[name], manifest["provider_identity_sha256"]
            )
            pinned(name)
        instance = manifest["instance_id"]
        binary = Path(os.environ["DB_KERNEL_BETA_BINARY"])
        observations = []
        startup_observation = None
        pin_atoms = f"{cases[0]['before']}/outcomes.json"
        initial_atoms = json.loads(pinned(pin_atoms).read_text())["atoms"][
            "rows"
        ]
        self.assertEqual(len(initial_atoms), 2)
        compared_files = {"manifest.json"}

        with tempfile.TemporaryDirectory(
            prefix="c115-atom-", dir="/private/tmp"
        ) as tmp:
            root = Path(tmp)
            baseline = (
                startup["before_database"]
                if startup
                else f"{cases[0]['before']}/project.duckdb"
            )
            if startup:
                self.assertEqual(
                    hashes[baseline], startup["before_database_sha256"]
                )
            db, sock, grant = (
                root / "project.duckdb",
                root / "s",
                root / "grant",
            )
            self.assertFalse(Path(str(packet / baseline) + ".wal").exists())
            shutil.copyfile(pinned(baseline), db)
            self.assertEqual(digest(db), hashes[baseline])
            secret = "disposable-fixture-grant"
            grant.write_text(secret)
            grant.chmod(0o600)
            launched = time.perf_counter_ns()
            process = subprocess.Popen(
                [
                    str(binary),
                    "--fixture-grant",
                    str(db),
                    str(sock),
                    instance,
                    str(grant),
                    os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                    *(["--await-startup"] if startup else []),
                ]
            )

            compared_files.add(baseline)

            def verify_staged(generation, submission, stream):
                for sql, rows in (
                    (
                        f"SELECT submission FROM ops.capture_uploads WHERE generation = '{generation}'::UUID",
                        [[submission]],
                    ),
                    (
                        f"SELECT decode(payload) FROM stg.capture_parts WHERE generation = '{generation}'::UUID ORDER BY ordinal",
                        [[stream.decode("utf-8")]],
                    ),
                ):
                    self.assertEqual(
                        request(
                            sock,
                            "/database/read",
                            {"instance_id": instance, "sql": sql},
                        ),
                        (200, {"result": {"rows": rows}}),
                    )

            def compare_snapshot(label):
                checkpoint = f"{label}/project.duckdb"
                outcomes = f"{label}/outcomes.json"
                pinned(checkpoint)
                compared_files.update((checkpoint, outcomes))
                records = json.loads(pinned(outcomes).read_text())
                matched = []
                for key, reference in records.items():
                    observed = request(
                        sock,
                        "/database/read",
                        {"instance_id": instance, "sql": reference["sql"]},
                    )
                    self.assertEqual(
                        observed,
                        (200, {"result": {"rows": reference["rows"]}}),
                        f"{label} {key}",
                    )
                    matched.append(key)
                expected = sorted(
                    [src, target]
                    for src, label, target in records["relations"]["rows"]
                    if label == "REFERENCES"
                )
                graph = """SELECT source, target FROM GRAPH_TABLE(anechoic
                    MATCH (a:Reference)-[e:"REFERENCES"]->(b:Reference)
                    COLUMNS (a.ref AS source, b.ref AS target)) ORDER BY source, target"""
                self.assertEqual(
                    request(
                        sock,
                        "/database/read",
                        {"instance_id": instance, "sql": graph},
                    ),
                    (200, {"result": {"rows": expected}}),
                    label,
                )
                return matched

            try:
                for _ in range(2000):
                    if sock.exists():
                        break
                    self.assertIsNone(
                        process.poll(), "Atom replay exited before readiness"
                    )
                    time.sleep(0.005)
                else:
                    self.fail("Atom replay did not become ready")
                startup_ns = time.perf_counter_ns() - launched
                if startup:
                    name = startup["pre_state"]
                    pre = json.loads(pinned(name).read_text())
                    self.assertFalse(pre["prepared_store_initialized"])
                    self.assertTrue(pre["capture_is_none"])
                    compared_files.add(name)
                    for key in ("submission", "stream"):
                        self.assertEqual(
                            hashes[startup[key]], startup[f"{key}_sha256"]
                        )
                    for key in (
                        "wire",
                        "request_body",
                        "response_body",
                        "submission",
                        "stream",
                    ):
                        pinned(startup[key])
                        compared_files.add(startup[key])
                    reference = json.loads(pinned(startup["wire"]).read_text())
                    request_body = pinned(startup["request_body"]).read_bytes()
                    response_body = pinned(
                        startup["response_body"]
                    ).read_bytes()
                    self.assertEqual(
                        reference["request_json"], json.loads(request_body)
                    )
                    self.assertEqual(
                        reference["response_json"], json.loads(response_body)
                    )
                    self.assertEqual(
                        reference["request_json"],
                        {"generation": startup["generation"]},
                    )
                    self.assertEqual(reference["route"], startup["route"])
                    read_request = {"instance_id": instance, "sql": "SELECT 1"}
                    self.assertEqual(
                        request(sock, "/database/read", read_request)[0], 503
                    )
                    self.assertEqual(
                        raw_request(sock, startup["route"], request_body)[0],
                        403,
                    )
                    missing = {
                        "generation": "00000000-0000-0000-0000-000000000000"
                    }
                    self.assertEqual(
                        request(sock, startup["route"], missing, secret)[0],
                        400,
                    )
                    self.assertEqual(
                        request(sock, "/database/read", read_request)[0], 503
                    )
                    before = time.perf_counter_ns()
                    reply = raw_request(
                        sock, startup["route"], request_body, secret
                    )
                    elapsed = time.perf_counter_ns() - before
                    self.assertEqual(
                        reply, (reference["status"], response_body)
                    )
                    self.assertEqual(
                        hashes[f"{startup['after']}/project.duckdb"],
                        startup["after_database_sha256"],
                    )
                    verify_staged(
                        startup["generation"],
                        pinned(startup["submission"])
                        .read_text()
                        .removesuffix("\n"),
                        pinned(startup["stream"]).read_bytes(),
                    )
                    expected_scopes = next(
                        frame[1]
                        for frame in map(
                            json.loads,
                            pinned(startup["stream"]).read_text().splitlines(),
                        )
                        if isinstance(frame, list)
                        and frame[0] == "deferred_archives"
                    )
                    for sql, rows in (
                        (
                            "SELECT atom_epoch, graph_epoch FROM ops.c115_rebuild_basis",
                            [[1, 0]],
                        ),
                        (
                            "SELECT model_path, digest, generation_digest FROM ops.c115_model_pin",
                            [manifest["model_pin"]],
                        ),
                        (
                            "SELECT capture_mode, deferred FROM ops.source_generations WHERE scope='atoms'",
                            [["foreground", expected_scopes]],
                        ),
                    ):
                        self.assertEqual(
                            request(
                                sock,
                                "/database/read",
                                {"instance_id": instance, "sql": sql},
                            ),
                            (200, {"result": {"rows": rows}}),
                        )
                    matched = compare_snapshot(startup["after"])
                    source_graph = json.loads(
                        pinned(startup["stream"]).read_bytes().splitlines()[-1]
                    )["result"]
                    for table, expected in (
                        (
                            "import_nodes",
                            [row + [None] for row in source_graph["facts"][0]],
                        ),
                        ("module_imports", source_graph["facts"][1]),
                        ("import_edges", source_graph["facts"][2]),
                    ):
                        status, observed = request(
                            sock,
                            "/database/read",
                            {
                                "instance_id": instance,
                                "sql": f"SELECT * FROM {table}",
                            },
                        )
                        self.assertEqual(status, 200)
                        self.assertCountEqual(
                            observed["result"]["rows"], expected
                        )
                    self.assertEqual(
                        request(
                            sock,
                            startup["route"],
                            reference["request_json"],
                            secret,
                        )[0],
                        400,
                    )
                    startup_observation = dict(
                        status=reply[0],
                        body=json.loads(reply[1]),
                        elapsed_ns=elapsed,
                        after_queries=matched,
                        graph_fact_tables=[
                            "import_nodes",
                            "module_imports",
                            "import_edges",
                        ],
                    )

                _, retained = request(
                    sock,
                    "/database",
                    {
                        "instance_id": instance,
                        "operation": "run",
                        "args": [
                            "SELECT reference FROM atoms ORDER BY reference"
                        ],
                        "kwargs": {
                            "page_size": 1,
                            "result_delivery": "inline",
                        },
                    },
                )
                self.assertEqual(
                    retained["result"]["rows"], [[initial_atoms[0][0]]]
                )
                result_id = retained["result"]["query_id"]
                for position, case in enumerate(cases):
                    with self.subTest(case=case["case"]):
                        before = compare_snapshot(case["before"])
                        for label in ("before", "after"):
                            checkpoint = case[f"{label}_database"]
                            self.assertEqual(
                                checkpoint["path"],
                                f"{case[label]}/project.duckdb",
                            )
                            self.assertEqual(
                                hashes[checkpoint["path"]],
                                checkpoint["sha256"],
                            )
                        artifacts = {}
                        for key in (
                            "wire",
                            "submission",
                            "stream",
                            "request_body",
                            "response_body",
                        ):
                            name = case[key]
                            self.assertEqual(
                                hashes[name], case[f"{key}_sha256"]
                            )
                            artifacts[key] = pinned(name).read_bytes()
                            compared_files.add(name)
                        reference = json.loads(artifacts["wire"])
                        submission = (
                            artifacts["submission"]
                            .decode("utf-8")
                            .removesuffix("\n")
                        )
                        stream = artifacts["stream"]
                        generation = case["generation"]
                        self.assertEqual(
                            reference["request_json"],
                            {"generation": generation},
                        )
                        self.assertEqual(
                            reference["request_json"],
                            json.loads(artifacts["request_body"]),
                        )
                        self.assertEqual(
                            reference["response_json"],
                            json.loads(artifacts["response_body"]),
                        )
                        if startup or position:
                            statements = [
                                {
                                    "sql": "INSERT INTO ops.capture_uploads VALUES (?::UUID, 1, ?)",
                                    "parameters": [generation, submission],
                                },
                                {
                                    "sql": "INSERT INTO stg.capture_parts VALUES (?::UUID, 0, from_base64(?))",
                                    "parameters": [
                                        generation,
                                        base64.b64encode(stream).decode(
                                            "ascii"
                                        ),
                                    ],
                                },
                            ]
                            self.assertEqual(
                                request(
                                    sock,
                                    "/database/write",
                                    {
                                        "instance_id": instance,
                                        "statements": statements,
                                    },
                                    secret,
                                ),
                                (200, {"result": {"executed": 2}}),
                            )
                        verify_staged(generation, submission, stream)
                        start = time.perf_counter_ns()
                        status, raw_body = raw_request(
                            sock,
                            reference["route"],
                            artifacts["request_body"],
                            secret,
                        )
                        elapsed = time.perf_counter_ns() - start
                        self.assertEqual(
                            (status, raw_body),
                            (reference["status"], artifacts["response_body"]),
                        )
                        body = json.loads(raw_body)
                        after = compare_snapshot(case["after"])
                        _, page = request(
                            sock,
                            "/database",
                            {
                                "instance_id": instance,
                                "operation": "page",
                                "args": [result_id, 1],
                                "kwargs": {
                                    "page_size": 1,
                                    "result_delivery": "inline",
                                },
                            },
                        )
                        self.assertEqual(
                            page["result"]["rows"], [[initial_atoms[1][0]]]
                        )
                        observations.append(
                            dict(
                                case=case["case"],
                                status=status,
                                body=body,
                                elapsed_ns=elapsed,
                                before_queries=before,
                                after_queries=after,
                            )
                        )
            finally:
                process.terminate()
                process.wait(timeout=5)
        for name in sorted(compared_files):
            pinned(name)
        self.assertEqual(digest(ledger), ledger_hash)
        self.assertEqual(len(observations), len(cases))
        print(
            "C115_ATOM_REPLAY="
            + json.dumps(
                dict(
                    packet_sha256=ledger_hash,
                    binary_sha256=digest(binary),
                    source_commit=manifest["source_commit"],
                    startup_ns=startup_ns,
                    project_manifest=manifest["manifest_ref"],
                    startup_publication=startup_observation,
                    standalone_checks=[
                        "DuckPGQ REFERENCES",
                        "retained Result paging",
                    ],
                    cases=observations,
                ),
                sort_keys=True,
            ),
            flush=True,
        )


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(
    os.environ.get("C115_CURRENT_STARTUP_SPECIMEN"),
    "no verified Current startup specimen supplied",
)
class CurrentStartupWire(unittest.TestCase):
    def setUp(self):
        self.specimen = Path(os.environ["C115_CURRENT_STARTUP_SPECIMEN"])
        expected = os.environ["C115_CURRENT_STARTUP_SHA256"]
        ledger = (self.specimen / "sha256.txt").read_bytes()
        self.assertEqual(hashlib.sha256(ledger).hexdigest(), expected)
        self.specimens = {}
        for line in ledger.decode().splitlines():
            digest, name = line.split("  ", 1)
            self.assertIn(
                name,
                {"submission.json", "bound-submission.json", "stream.jsonl"},
            )
            data = (self.specimen / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
            self.specimens[name] = data
        self.header = json.loads(self.specimens["bound-submission.json"])
        self.stream = self.specimens["stream.jsonl"].decode()
        self.instance = self.header["instance_id"]
        self.root = Path(
            self.enterContext(
                tempfile.TemporaryDirectory(
                    dir="/private/tmp", prefix="c115-native-"
                )
            )
        )
        self.socket = self.root / "s"
        self.database = self.root / "project.duckdb"
        self.grant = self.root / "grant"
        self.token = "disposable-native-startup-fixture-token"
        self.grant.write_text(self.token)
        self.grant.chmod(0o600)
        self.addCleanup(self.stop)

    def start(self, *, await_startup=True, fixture=True):
        self.process = subprocess.Popen(
            [
                os.environ["DB_KERNEL_BETA_BINARY"],
                *(["--fixture-grant"] if fixture else []),
                str(self.database),
                str(self.socket),
                self.instance,
                str(self.grant),
                os.environ["ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY"],
                *(["--await-startup"] if await_startup else []),
            ]
        )
        for _ in range(150):
            if self.socket.exists() or self.process.poll() is not None:
                break
            time.sleep(0.02)
        self.assertTrue(self.socket.exists())

    def stop(self):
        process = getattr(self, "process", None)
        if process is not None and process.poll() is None:
            process.terminate()
            process.wait(timeout=5)
        self.socket.unlink(missing_ok=True)

    def stage(self, header, stream):
        generation = os.urandom(16).hex()
        commands = [
            ("CREATE SCHEMA IF NOT EXISTS ops", []),
            ("CREATE SCHEMA IF NOT EXISTS stg", []),
            (
                "CREATE TABLE IF NOT EXISTS ops.capture_uploads(generation UUID, part_count BIGINT, submission VARCHAR)",
                [],
            ),
            (
                "CREATE TABLE IF NOT EXISTS stg.capture_parts(generation UUID, ordinal BIGINT, payload BLOB)",
                [],
            ),
            (
                "INSERT INTO ops.capture_uploads VALUES (?::UUID, 1, ?)",
                [generation, header],
            ),
            (
                "INSERT INTO stg.capture_parts VALUES (?::UUID, 0, encode(?))",
                [generation, stream],
            ),
        ]
        status, response = request(
            self.socket,
            "/database/write",
            {
                "instance_id": self.instance,
                "statements": [
                    {"sql": sql, "parameters": values}
                    for sql, values in commands
                ],
            },
            self.token,
        )
        self.assertEqual(status, 200, response)
        return generation

    def publish(self, header, stream):
        generation = self.stage(header, stream)
        return request(
            self.socket,
            "/database/startup-publication",
            {"generation": generation},
            self.token,
        )

    def read(self, sql):
        return request(
            self.socket,
            "/database/read",
            {"instance_id": self.instance, "sql": sql},
        )

    def rejected(self, header, stream, message):
        status, response = self.publish(header, stream)
        self.assertEqual(status, 400, response)
        self.assertIn(message, response["error"]["message"])
        self.assertEqual(self.read("SELECT 1")[0], 503)

    def test_current_wire_with_null_selection(self):
        self.start()
        header = self.specimens["submission.json"].decode()
        self.assertEqual(
            self.publish(header, self.stream),
            (200, {"result": {"accepted": True}}),
        )
        self.assertEqual(
            self.read("SELECT reference FROM main.atoms"),
            (200, {"result": {"rows": [["AN-S-1"]]}}),
        )

    def test_bound_selection_rolls_back_and_pins_model(self):
        self.start()
        header = json.dumps(self.header)
        self.rejected(
            header, self.stream + "{}\n", "did not match any variant"
        )
        self.stop()
        self.start(await_startup=False)
        self.assertEqual(
            self.read(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_name IN ('atoms', 'source_generations', 'c115_model_pin')"
            ),
            (200, {"result": {"rows": []}}),
        )
        self.stop()
        self.start()
        self.assertEqual(
            self.publish(header, self.stream),
            (200, {"result": {"accepted": True}}),
        )
        self.stop()
        self.start()
        different = json.loads(header)
        different["model_pin"][2] = "f" * 64
        self.rejected(
            json.dumps(different),
            self.stream,
            "Project or Model binding differs",
        )
        self.assertEqual(
            self.publish(header, self.stream),
            (200, {"result": {"accepted": True}}),
        )
        self.assertEqual(
            self.read(
                "SELECT model_path, digest, generation_digest FROM ops.c115_model_pin"
            ),
            (200, {"result": {"rows": [self.header["model_pin"]]}}),
        )

    def test_rejects_foreign_project_manifest_and_model_reference(self):
        self.start()
        for key, value, message in (
            ("instance_id", "f" * 64, "Project or Model binding differs"),
            ("root", "/foreign", "Project or Model binding differs"),
            ("manifest_sha256", "f" * 64, "Manifest binding differs"),
            ("manifest_ref", "AN-S-1@99", "Manifest binding differs"),
            (
                "structure_snapshot",
                "/foreign/structure.json",
                "Project or Model binding differs",
            ),
        ):
            with self.subTest(key=key):
                selection = {**self.header["selection"], key: value}
                self.rejected(
                    json.dumps({**self.header, "selection": selection}),
                    self.stream,
                    message,
                )

    def test_rejects_malformed_and_foreign_status(self):
        self.start()
        raw, remaining = self.stream.split("\n", 1)
        domains = json.loads(raw)[1]
        header = json.dumps(self.header)
        for changed, message in (
            ({**domains, "X": ["active"]}, "unknown field"),
            ({**domains, "P": "active"}, "invalid type"),
            (
                {**domains, "T": ["active", "active"]},
                "Invalid Atom capture Status domain",
            ),
            (
                {**domains, "S": ["archived"]},
                "outside its capture family domain",
            ),
        ):
            with self.subTest(message=message):
                self.rejected(
                    header,
                    json.dumps(["status_domains", changed]) + "\n" + remaining,
                    message,
                )

    def test_rejects_ticket_status_on_a_spec_carrier(self):
        self.start()
        frames = [json.loads(line) for line in self.stream.splitlines()]
        atom = next(
            frame[1] for frame in frames if frame and frame[0] == "atoms"
        )
        atom["status"] = atom["header_json"]["state"]["status"] = "done"
        changed_stream = "".join(json.dumps(frame) + "\n" for frame in frames)
        self.rejected(
            json.dumps(self.header),
            changed_stream,
            "outside its capture family domain",
        )

    def test_scoped_runtime_still_blocks_pre_ready_writes(self):
        self.grant.write_text(
            json.dumps(
                {
                    "instance_id": self.instance,
                    "grants": [
                        {
                            "component": "C68",
                            "token": self.token,
                            "operations": ["transaction"],
                        }
                    ],
                }
            )
        )
        self.start(fixture=False)
        status, response = request(
            self.socket,
            "/database/write",
            {
                "instance_id": self.instance,
                "statements": [
                    {"sql": "CREATE TABLE premature(i INT)", "parameters": []}
                ],
            },
            self.token,
            caller="C68",
        )
        self.assertEqual(status, 503, response)
