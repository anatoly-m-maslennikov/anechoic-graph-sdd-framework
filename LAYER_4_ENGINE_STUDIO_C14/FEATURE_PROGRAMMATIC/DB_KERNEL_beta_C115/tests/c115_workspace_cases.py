"""Workspace view and revision fixture checks."""

import os
import subprocess
import tempfile
import time
from pathlib import Path
import threading

from test_process import request


def open_workspace(self, interface, root):
    self.assertEqual(interface("workspace_list"), {"result": {"items": []}})
    workspace = interface("workspace_open", session_id="alpha")["result"]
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
    other = interface("workspace_open", session_id="beta")["result"]
    self.assertNotEqual(other["active_view_id"], view)
    self.assertIn(
        "error",
        interface("view_get", workspace_id="beta", view_id=view),
    )
    self.assertIn(
        "error",
        interface("view_remove", workspace_id="alpha", view_id=view),
    )
    refs = {"workspace_id": "alpha", "view_id": view}

    return view, refs


def check_workspace_revisions(self, interface, refs):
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

    writers = [threading.Thread(target=update, args=(i,)) for i in range(2)]
    for writer in writers:
        writer.start()
    for writer in writers:
        writer.join(timeout=5)
    self.assertEqual(sum("result" in r for r in responses), 1, responses)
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
    self.assertEqual(interface("view_check", **refs)["result"]["valid"], True)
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
    self.assertEqual((paged["query_id"], paged["rows"]), (query_id, [[1]]))
    return sql, query_id


def check_workspace_views(self, interface, refs, sql, query_id):
    view = refs["view_id"]
    renamed = interface("view_rename", **refs, name="Numbers")["result"]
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
        interface("view_list", workspace_id="alpha")["result"]["views"][0][
            "id"
        ],
        created,
    )
    self.assertNotIn(
        "sql",
        interface("view_list", workspace_id="alpha")["result"]["views"][0],
    )
    self.assertEqual(
        interface("view_focus", **refs)["result"]["active_view_id"],
        view,
    )
    saved = interface("view_save", **refs)["result"]
    self.assertEqual(
        (saved["kind"], saved["sql"], saved["name"]),
        ("view", sql, "Numbers"),
    )
    self.assertIn(
        "result",
        interface("view_remove", workspace_id="alpha", view_id=created),
    )
    return duplicated


def check_workspace_failures(self, interface, refs, sock, query_id):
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
    self.assertEqual((failed["status"], failed["query_id"]), ("failed", None))
    self.assertIn(
        "error",
        interface("view_fetch", **refs, result_delivery="inline"),
    )


def check_persisted_workspace(self, interface, view, duplicated):
    persisted = interface("workspace_get", workspace_id="alpha")["result"]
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


def run_workspace_revisions_results_and_restart(self):
    from c115_workspace_cases import (
        open_workspace,
        check_workspace_revisions,
        check_workspace_views,
        check_persisted_workspace,
        check_workspace_failures,
    )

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
            view, refs = open_workspace(self, interface, root)

            sql, query_id = check_workspace_revisions(self, interface, refs)

            duplicated = check_workspace_views(
                self, interface, refs, sql, query_id
            )

            check_workspace_failures(self, interface, refs, sock, query_id)

            stop(process)
            process = start()
            check_persisted_workspace(self, interface, view, duplicated)
        finally:
            if process is not None:
                stop(process)
