"""Workbench grid, file delivery and saved view fixture checks."""

import os
import subprocess
import tempfile
import shutil
from pathlib import Path
import json
import time


from test_process import request


def check_grid_and_bookmark(self, op):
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
    return sql, bookmark, result


def check_grid(self, op, result):
    self.assertNotIn("sql", result)
    self.assertEqual(
        [c["name"] for c in result["columns"]], ["x", "x", "memo"]
    )
    self.assertEqual(result["rows"], [["Alpha", 1, "😀"]])
    result_id = result["query_id"]
    self.assertEqual(op("pin", [result_id]), {"result": None})
    grid = {
        "filters": [{"column": 0, "operator": "contains", "value": "aLp"}],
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
    self.assertEqual(page["rows"], [["Alpha", 4, 'a,"b"'], ["Alpha", 1, "😀"]])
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
    self.assertEqual((preview["rows"], preview["has_more"]), ([], True))

    return result_id


def check_result_files(self, op, root, sql, result_id):
    full = op("run", [sql], page_size=1, result_delivery="file")["result"][
        "result_file"
    ]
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


def check_query_types_and_views(self, op, root, bookmark, sql):
    self.assertEqual(op("check", ["SELECT '😀'", 10])["result"]["valid"], True)
    self.assertIn("error", op("check", ["SELECT '😀'"], cursor_position=9))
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
        op("load", ["https://workbench.invalid/?query=" + bookmark])["result"][
            "sql"
        ],
        sql,
    )
    self.assertEqual(
        {
            item["saved_query_id"]
            for item in op("saved_list", limit=2)["result"]["items"]
        },
        {bookmark, view["saved_query_id"]},
    )


def run_grid_delivery_bookmarks_and_retained_lifecycle(self):
    from c115_workbench_grid import (
        check_grid,
        check_grid_and_bookmark,
        check_query_types_and_views,
        check_result_files,
    )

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
        sql, bookmark, result = check_grid_and_bookmark(self, op)
        result_id = check_grid(self, op, result)

        check_result_files(self, op, root, sql, result_id)

        check_query_types_and_views(self, op, root, bookmark, sql)

        def check_partial_and_expiry():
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
                op(
                    "page",
                    [partial["query_id"], 0],
                    result_delivery="inline",
                )["result"]["rows"],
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
                "error",
                op("page", [result_id, 0], result_delivery="inline"),
            )

        check_partial_and_expiry()

        orphan = op("run", ["SELECT 9"], result_delivery="inline")["result"][
            "query_id"
        ]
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
