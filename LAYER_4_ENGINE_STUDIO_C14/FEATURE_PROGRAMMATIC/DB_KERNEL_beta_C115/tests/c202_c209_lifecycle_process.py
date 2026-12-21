"""Exercise C209 against the real C202 process on disposable databases."""

import argparse
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import time
from dataclasses import replace
from types import SimpleNamespace
import uuid


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from DATABASE_ADAPTER._c209 import (
    AdmissionContext, BatchAdmissionContext, C209Adapter, DatabaseCallError,
)


def expect_failure(code, action):
    try:
        action()
    except DatabaseCallError as exc:
        assert exc.code == code, (code, exc.code)
    else:
        raise AssertionError(f"Expected {code}")


def check(binary, *, with_sql=False, project_copy=None):
    if project_copy is not None:
        project_copy = project_copy.resolve(strict=True)
        source_root = Path(__file__).resolve().parents[4]
        if project_copy != source_root or (project_copy / ".git").exists():
            raise ValueError("Run the canary script from the root of a Git archive copy")
    with (tempfile.TemporaryDirectory(prefix="c202-life-", dir="/tmp") as tmp,
          tempfile.TemporaryDirectory(prefix=".c202-db-canary-", dir=project_copy) as data):
        root = Path(tmp).resolve()
        data = Path(data).resolve()
        socket_path = root / "db.sock"
        target = data / "project.duckdb"
        second = data / "other.duckdb"
        server_instance = str(uuid.uuid4())
        caller_token = secrets.token_urlsafe(32)
        runtime_instance = str(uuid.uuid4())

        def context(operation, ref):
            return AdmissionContext("test-project", "test-runtime", runtime_instance,
                                    "project", "test-storage", "project-db", operation, ref)

        def grant(scope, mode=None, *, path=target):
            row = {**vars(scope), "caller": "C209", "bearer": caller_token}
            if path is not None:
                row["path"] = str(path)
            if mode is not None:
                row["mode"] = mode
            return row

        def adapter(scope):
            operations = ("create_database", "open_database")
            if with_sql:
                operations += ("execute_query", "execute_query_batch")
            credential = SimpleNamespace(socket_path=socket_path, instance_id=runtime_instance,
                                         component="C209", token=caller_token,
                                         operations=operations)
            return C209Adapter(socket_path, scope, credential=credential,
                               server_instance=server_instance)

        create_scope = context("provision_database", "test-create")
        ro_scope = context("open_read", "test-ro")
        rw_scope = context("open_write", "test-rw")
        ro_sql = context("read_sql", "test-ro-sql")
        rw_sql = context("write_sql", "test-rw-sql")
        batch = BatchAdmissionContext(**vars(context("prepare_schema", "test-batch")))
        secondary_create = replace(create_scope, authority_ref="test-create-secondary",
                                   database="other", storage_id="other-storage", target="other-db")
        config = {"server_instance": server_instance,
                  "create_database": [grant(create_scope)],
                  "open_database": [grant(ro_scope, "RO"), grant(rw_scope, "RW")]}
        if with_sql:
            config["create_database"].append(grant(secondary_create, path=second))
            config["execute_query"] = [
                {**grant(ro_sql, "RO", path=None), "open_authority_ref": ro_scope.authority_ref},
                {**grant(rw_sql, "RW", path=None), "open_authority_ref": rw_scope.authority_ref},
                {**grant(batch, "RW", path=None), "open_authority_ref": rw_scope.authority_ref,
                 "internal_batch": True},
            ]
        grants_file = root / "grants.json"
        with open(grants_file, "x", encoding="utf-8", opener=private_file) as file:
            json.dump(config, file)
        args = [binary, "--c202", socket_path, grants_file]
        env = {**os.environ, "ANECHOIC_C202_RUNTIME_TOKEN": secrets.token_urlsafe(32)}
        with subprocess.Popen(args, cwd=root, env=env) as process:
            try:
                deadline = time.monotonic() + 5
                while not socket_path.exists():
                    if process.poll() is not None or time.monotonic() >= deadline:
                        raise RuntimeError(f"C202 did not start: {process.poll()}")
                    time.sleep(0.05)
                create = adapter(create_scope)
                read = adapter(ro_scope)
                write = adapter(rw_scope)

                expect_failure("database_missing", lambda: write.open_write("missing"))
                assert not target.exists()
                expect_failure("database_grant_denied", lambda: read.open_write("wrong-mode"))
                receipt = create.provision_database("create")
                assert receipt == {"database": "project", "invocation_id": "create",
                                   "server_instance": server_instance}
                original = target.stat()
                expect_failure("database_exists", lambda: create.provision_database("repeat-create"))
                assert (target.stat().st_dev, target.stat().st_ino) == (original.st_dev, original.st_ino)

                ro = read.open_read("open-read")
                rw = write.open_write("open-write")
                assert ro.mode == "RO" and rw.mode == "RW" and ro.connection_id != rw.connection_id
                assert read.open_read("reopen-read").connection_id == ro.connection_id
                assert write.open_write("reopen-write").connection_id == rw.connection_id
                if with_sql:
                    adapter(secondary_create).provision_database("create-secondary")
                    check_sql(read, write, ro, rw, ro_sql, rw_sql, batch, second)
                    write.write_sql(rw, "before-restart", "tx-before-restart",
                                    "INSERT INTO demo VALUES (17)", context=rw_sql)
                    # Leave a committed WAL for the next process to recover.
                    assert target.with_suffix(".duckdb.wal").is_file()
                    process.kill()
                    process.wait(timeout=5)
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()

        if with_sql:
            socket_path.unlink()
            server_instance = str(uuid.uuid4())
            config["server_instance"] = server_instance
            with grants_file.open("w", encoding="utf-8") as file:
                json.dump(config, file)
            with subprocess.Popen(args, cwd=root, env=env) as restarted:
                try:
                    deadline = time.monotonic() + 5
                    while not socket_path.exists():
                        if restarted.poll() is not None or time.monotonic() >= deadline:
                            raise RuntimeError(f"C202 did not restart: {restarted.poll()}")
                        time.sleep(0.05)
                    read = adapter(ro_scope)
                    recovered = read.open_read("recovered-ro")
                    assert recovered.connection_id != ro.connection_id
                    result = read.read_sql(recovered, "read-recovered", "SELECT id FROM demo ORDER BY id",
                                           context=ro_sql)
                    assert result["data"]["rows"] == [[7], [8], [17]]
                finally:
                    if restarted.poll() is None:
                        restarted.terminate()
                        try:
                            restarted.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            restarted.kill()
                            restarted.wait()


def check_sql(read, write, ro, rw, ro_scope, rw_scope, batch, second):
    def statement(tag, sql, parameters=()):
        reply = write.write_sql(rw, tag, "tx-" + tag, sql, parameters, context=rw_scope)
        assert reply["outcome"]["settlement"] == "committed"
        assert len(reply["results"]) == 1
        return reply["results"][0]

    assert statement("create-table", "CREATE TABLE demo (id INTEGER PRIMARY KEY)") is None
    assert statement("insert", "INSERT INTO demo VALUES (?) RETURNING id", [7])["rows"] == [[7]]
    assert statement("rw-query", "SELECT id FROM demo")["rows"] == [[7]]
    assert read.read_sql(ro, "ro-query", "SELECT id FROM demo WHERE id = ?", [7],
                         context=ro_scope)["data"] == {"column_names": ["id"], "rows": [[7]]}
    assert read.read_sql(ro, "zero-rows", "SELECT id FROM demo WHERE FALSE",
                         context=ro_scope)["data"] == {"column_names": ["id"], "rows": []}

    results = write.internal_batch(rw, "batch", "tx-batch", [
        ("INSERT INTO demo VALUES (8)", []), ("SELECT id FROM demo ORDER BY id", []),
    ], batch_context=batch)["results"]
    assert results == [None, {"column_names": ["id"], "rows": [[7], [8]]}]
    expect_failure("transaction_aborted", lambda: write.internal_batch(rw, "rollback", "tx-rollback", [
        ("INSERT INTO demo VALUES (9)", []), ("INSERT INTO demo VALUES (7)", []),
    ], batch_context=batch))
    assert statement("check-rollback", "SELECT id FROM demo ORDER BY id")["rows"] == [[7], [8]]
    expect_failure("transaction_aborted", lambda: write.internal_batch(
        rw, "oversized-result", "tx-oversized-result",
        [("INSERT INTO demo VALUES (9)", []), ("SELECT repeat('x', 9000000)", [])],
        batch_context=batch))
    assert statement("check-budget-rollback", "SELECT count(*) FROM demo WHERE id = 9")["rows"] == [[0]]
    expect_failure("database_grant_denied", lambda: write.internal_batch(
        rw, "wrong-batch-grant", "tx-wrong-batch",
        [("SELECT 1", []), ("SELECT 2", [])],
        batch_context=replace(batch, authority_ref="unissued-batch")))
    try:
        statement("multi-statement", "INSERT INTO demo VALUES (9); SELECT id FROM demo")
    except DatabaseCallError as exc:
        assert exc.code in ("invalid_input", "transaction_aborted"), exc.code
    else:
        raise AssertionError("Ordinary RW unexpectedly accepted two statements")
    assert statement("check-single-limit", "SELECT count(*) FROM demo WHERE id = 9")["rows"] == [[0]]
    try:
        statement("caller-commit", "COMMIT")
    except DatabaseCallError as exc:
        assert exc.code in ("invalid_input", "transaction_aborted"), exc.code
    else:
        raise AssertionError("Ordinary RW unexpectedly accepted caller transaction control")

    escaped = str(second).replace("'", "''")
    statement("attach", f"ATTACH '{escaped}' AS other_local")
    statement("create-other", "CREATE TABLE other_local.main.note (id INTEGER)")
    statement("write-other", "INSERT INTO other_local.main.note VALUES (42)")
    assert statement("read-other", "SELECT id FROM other_local.main.note")["rows"] == [[42]]


def private_file(path, flags):
    return os.open(path, flags, 0o600)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--sql", action="store_true")
    parser.add_argument("--project-copy", type=Path)
    args = parser.parse_args()
    check(args.binary.resolve(strict=True), with_sql=args.sql or args.project_copy is not None,
          project_copy=args.project_copy)
    if args.project_copy is not None:
        print("C202/C209 copied-project DB canary passed")
    else:
        print("C202/C209 lifecycle and SQL checks passed" if args.sql else
              "C202/C209 lifecycle process checks passed")
