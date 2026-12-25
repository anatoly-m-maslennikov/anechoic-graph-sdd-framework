"""Exercise C209 against the real C202 process on disposable databases."""

import argparse
import http.client
import http.server
import json
import os
import secrets
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from dataclasses import replace
from functools import partial
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
    C209Adapter,
    DatabaseCallError,
    DatabaseOutcomeUnknown,
)


class UnixHttp(http.client.HTTPConnection):
    def __init__(self, path):
        super().__init__("localhost", timeout=5)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(str(self.path))


class AbortRelay(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True

    def __init__(
        self,
        path,
        upstream,
        invocation_id,
        transaction_id,
        connection_id,
        case,
    ):
        self.upstream = upstream
        self.invocation_id = invocation_id
        self.transaction_id = transaction_id
        self.connection_id = connection_id
        self.case = case
        self.forward_attempts = 0
        self.confirmed_reply = None
        self.failures = []
        super().__init__(str(path), AbortHandler)


class AbortHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if not isinstance(relay := self.server, AbortRelay):
            raise TypeError("AbortHandler requires an AbortRelay")
        upstream = UnixHttp(relay.upstream)
        try:
            payload = self.rfile.read(int(self.headers["Content-Length"]))
            request = json.loads(payload)
            target = request.get("invocation_id") == relay.invocation_id
            if target:
                assert self.path == "/execute_query"
                assert request["connection_id"] == relay.connection_id
                assert (
                    request["execution"]["transaction_id"]
                    == relay.transaction_id
                )
                relay.forward_attempts += 1
            upstream.request(
                "POST", self.path, body=payload, headers=dict(self.headers)
            )
            response = upstream.getresponse()
            status = response.status
            body = response.read()
            if target:
                reply = json.loads(body)
                assert 400 <= status < 500
                assert reply["invocation_id"] == relay.invocation_id
                assert reply["error"]["code"] == "transaction_aborted"
                assert reply["error"]["connection_id"] == relay.connection_id
                assert reply["error"]["transaction_id"] == relay.transaction_id
                relay.confirmed_reply = reply
                # The Rust server actually rolled back. Mutate only the caller's
                # view, after settlement, according to the Lean-generated case.
                case = relay.case
                if case["response"] == "drop":
                    self.close_connection = True
                    return
                reply = {**reply, "error": dict(reply["error"])}
                if case["response"] == "unknown":
                    status = 503
                    reply["error"]["code"] = "commit_outcome_unknown"
                for source, field, owner in (
                    ("invocation", "invocation_id", reply),
                    ("connection", "connection_id", reply["error"]),
                    ("transaction", "transaction_id", reply["error"]),
                ):
                    if case[source] == "missing":
                        del owner[field]
                    elif case[source] == "foreign":
                        owner[field] += "-unrelated"
                body = json.dumps(reply).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except Exception as exc:
            relay.failures.append(exc)
            self.send_error(502)
        finally:
            upstream.close()

    def log_message(self, format, *args):
        pass


def expect_failure(code, action):
    try:
        action()
    except DatabaseCallError as exc:
        assert exc.code == code, (code, exc.code)
    else:
        raise AssertionError(f"Expected {code}")


def read_settlement_cases(path):
    document = json.loads(path.read_text(encoding="utf-8"))
    cases = document["cases"]
    if (
        document["schema"] != "c202-c209-settlement-cases/v2"
        or not isinstance(cases, list)
        or not cases
    ):
        raise ValueError(
            "Expected a nonempty Lean-generated settlement case file"
        )
    names = set()
    for case in cases:
        name = case["name"]
        if (
            not isinstance(name, str)
            or not name
            or len(name) > 64
            or name in names
            or not all(
                c.isascii() and (c.isalnum() or c in "-_") for c in name
            )
            or case["response"] not in {"abort", "unknown", "drop"}
            or any(
                case[key] not in {"match", "missing", "foreign"}
                for key in ("invocation", "connection", "transaction")
            )
            or case["expected"] not in {"confirmed_abort", "outcome_unknown"}
            or type(case["attempts"]) is not int
            or case["attempts"] < 1
        ):
            raise ValueError(
                f"Invalid Lean-generated settlement case: {name!r}"
            )
        names.add(name)
    grants = document["caller_grants"]
    if (
        not isinstance(grants, list)
        or not grants
        or {case["expected"] for case in grants} != {True, False}
    ):
        raise ValueError(
            "Expected positive and negative Lean-generated original-caller grants"
        )
    return cases, grants


def validate_project_copy(project_copy):
    project_copy = project_copy.resolve(strict=True)
    source_root = Path(__file__).resolve().parents[4]
    if project_copy != source_root or (project_copy / ".git").exists():
        raise ValueError(
            "Run the canary script from the root of a Git archive copy"
        )
    return project_copy


def generate_settlement_cases(lean, project_copy):
    formal = (
        project_copy
        / "_anechoic_anechoic/ENGINE_STUDIO_C200/_SPEC/FORMAL_LEAN"
    )
    endpoints = formal / "programmatic-endpoints"
    with tempfile.TemporaryDirectory(prefix="c202-lean-cases-") as tmp:
        scratch = Path(tmp)
        env = {
            **os.environ,
            "LEAN_PATH": os.pathsep.join(
                filter(
                    None,
                    (
                        str(scratch),
                        os.environ.get("LEAN_PATH"),
                    ),
                )
            ),
        }
        # Rebuild the generator's direct project modules from the candidate
        # so stale endpoint objects on LEAN_PATH cannot supply its oracle.
        for directory, module in (
            (formal / "programmatic-spec", "DatabaseAuthority"),
            (endpoints, "StudioShapes"),
            (endpoints, "DbServer"),
            (endpoints, "DbAdapter"),
        ):
            subprocess.run(
                [
                    lean,
                    "-DwarningAsError=true",
                    "-o",
                    scratch / f"{module}.olean",
                    f"{module}.lean",
                ],
                cwd=directory,
                env=env,
                check=True,
            )
        output = scratch / "settlement.json"
        subprocess.run(
            [
                lean,
                "-DwarningAsError=true",
                "--run",
                "C202SettlementCases.lean",
                output,
            ],
            cwd=endpoints,
            env=env,
            check=True,
        )
        return read_settlement_cases(output)


def startup_denied(process, socket_path):
    # Startup logging intentionally redacts the grants parser's internal error.
    return (
        process.returncode != 0
        and not socket_path.exists()
        and any(
            event.get("event") == "startup_failure"
            and event.get("phase") == "c202_start"
            for event in (
                json.loads(line) for line in process.stderr.splitlines()
            )
        )
    )


def check_owner_grants(binary, root, env, config, grant_cases):
    for index, case in enumerate(grant_cases):
        sock, path = root / f"grant-{index}.sock", root / f"grant-{index}.json"
        component, mode = case["original_component"], case["mode"]
        candidate = {
            "server_instance": config["server_instance"],
            "create_database": [],
            "open_database": [],
            "execute_query": [],
        }
        if mode == "PROVISION":
            candidate["create_database"] = [
                dict(
                    config["create_database"][0], original_component=component
                )
            ]
        else:
            opening = next(
                grant
                for grant in config["open_database"]
                if grant["mode"] == mode
            )
            execution = next(
                grant
                for grant in config["execute_query"]
                if grant["mode"] == mode
            )
            candidate["open_database"] = [
                dict(opening, original_component=component)
            ]
            candidate["execute_query"] = [
                dict(
                    execution,
                    original_component=component,
                    operation=case["operation"],
                    internal_batch=case["internal_batch"],
                    open_authority_ref=opening["authority_ref"],
                )
            ]
        with open(path, "x", encoding="utf-8", opener=private_file) as file:
            json.dump(candidate, file)
        args = [binary, "--c202", sock, path]
        if not case["expected"]:
            denied = subprocess.run(
                args,
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                timeout=5,
            )
            assert startup_denied(denied, sock), (case, denied.stderr)
        else:
            with subprocess.Popen(
                args, cwd=root, env=env, stderr=subprocess.PIPE
            ) as process:
                try:
                    deadline = time.monotonic() + 5
                    while not sock.exists():
                        if (
                            process.poll() is not None
                            or time.monotonic() >= deadline
                        ):
                            raise AssertionError(
                                f"C202 refused a Lean-admitted caller grant: {case}"
                            )
                        time.sleep(0.02)
                finally:
                    if process.poll() is None:
                        process.terminate()
    if grant_cases:
        print(
            f"PASS {len(grant_cases)} Lean-generated original-component grant cases"
        )


def wait_for_socket(process, socket_path, *, action):
    deadline = time.monotonic() + 5
    while not socket_path.exists():
        if process.poll() is not None or time.monotonic() >= deadline:
            raise RuntimeError(f"C202 did not {action}: {process.poll()}")
        time.sleep(0.05)


def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def check_foreign_owner(socket_path, caller_token, write, rw, rw_sql):
    # Same bearer, operation and handle, but the caller claim does not match
    # this Runtime-issued scope. Check the server and adapter separately.
    wrong_owner = {
        **vars(rw_sql),
        "original_component": "C211",
        "invocation_id": "wrong-owner",
        "connection_id": rw.connection_id,
        "execution": {
            "kind": "transaction",
            "transaction_id": "tx-wrong-owner",
            "statements": [{"sql": "SELECT 1"}],
        },
    }
    conn = UnixHttp(socket_path)
    try:
        conn.request(
            "POST",
            "/execute_query",
            json.dumps(wrong_owner),
            {
                "Content-Type": "application/json",
                "X-Anechoic-Component": "C209",
                "Authorization": "Bearer " + caller_token,
            },
        )
        reply = conn.getresponse()
        assert (
            reply.status == 403
            and json.loads(reply.read())["error"]["code"]
            == "database_grant_denied"
        )
    finally:
        conn.close()
    try:
        write.write_sql(
            rw,
            "foreign-owner-local",
            "tx-foreign-owner-local",
            "SELECT 1",
            context=replace(rw_sql, original_component="C211"),
        )
    except ValueError as error:
        assert str(error) == "C209 execute grant denied"
    else:
        raise AssertionError("C209 accepted a foreign original component")


def grant_row(caller_token, scope, mode=None, *, path: Path | None):
    row = {**vars(scope), "caller": "C209", "bearer": caller_token}
    if path is not None:
        row["path"] = str(path)
    if mode is not None:
        row["mode"] = mode
    return row


def check(
    binary,
    *,
    with_sql=False,
    project_copy=None,
    settlement_cases=(),
    grant_cases=(),
):
    if project_copy is not None:
        project_copy = validate_project_copy(project_copy)
        if not with_sql or not settlement_cases or not grant_cases:
            raise ValueError(
                "The copied-project canary requires generated SQL settlement and caller grant cases"
            )
    with (
        tempfile.TemporaryDirectory(prefix="c202-life-", dir="/tmp") as tmp,
        tempfile.TemporaryDirectory(
            prefix=".c202-db-canary-", dir=project_copy
        ) as data,
    ):
        root = Path(tmp).resolve()
        data = Path(data).resolve()
        socket_path = root / "db.sock"
        target = data / "project.duckdb"
        second = data / "other.duckdb"
        server_instance = str(uuid.uuid4())
        caller_token = secrets.token_urlsafe(32)
        runtime_instance = str(uuid.uuid4())

        def context(operation, ref, component="C204"):
            return AdmissionContext(
                "test-project",
                "test-runtime",
                runtime_instance,
                "project",
                "test-storage",
                "project-db",
                operation,
                ref,
                original_component=component,
            )

        grant = partial(grant_row, caller_token, path=target)

        def adapter(scope, *, via=None):
            operations = ("create_database", "open_database")
            if with_sql:
                operations += ("execute_query", "execute_query_batch")
            path = via or socket_path
            credential = SimpleNamespace(
                socket_path=path,
                instance_id=runtime_instance,
                component="C209",
                token=caller_token,
                operations=operations,
            )
            return C209Adapter(
                path,
                scope,
                credential=credential,
                server_instance=server_instance,
            )

        create_scope = context("provision_database", "test-create", "C201")
        ro_scope = context("open_read", "test-ro")
        rw_scope = context("open_write", "test-rw")
        ro_sql = context("read_sql", "test-ro-sql")
        rw_sql = context("write_sql", "test-rw-sql")
        batch = BatchAdmissionContext(
            **vars(context("prepare_schema", "test-batch"))
        )
        secondary_create = replace(
            create_scope,
            authority_ref="test-create-secondary",
            database="other",
            storage_id="other-storage",
            target="other-db",
        )
        config = {
            "server_instance": server_instance,
            "create_database": [grant(create_scope)],
            "open_database": [grant(ro_scope, "RO"), grant(rw_scope, "RW")],
        }
        if with_sql:
            config["create_database"].append(
                grant(secondary_create, path=second)
            )
            config["execute_query"] = [
                {
                    **grant(ro_sql, "RO", path=None),
                    "open_authority_ref": ro_scope.authority_ref,
                },
                {
                    **grant(rw_sql, "RW", path=None),
                    "open_authority_ref": rw_scope.authority_ref,
                },
                {
                    **grant(batch, "RW", path=None),
                    "open_authority_ref": rw_scope.authority_ref,
                    "internal_batch": True,
                },
            ]
        grants_file = root / "grants.json"
        with open(
            grants_file, "x", encoding="utf-8", opener=private_file
        ) as file:
            json.dump(config, file)
        args = [binary, "--c202", socket_path, grants_file]
        env = {
            **os.environ,
            "ANECHOIC_C202_RUNTIME_TOKEN": secrets.token_urlsafe(32),
        }
        if with_sql:
            # The opening and execution grants agree on C204. Only the named
            # batch owner check can reject assigning C211's operation to it.
            invalid = {
                **config,
                "execute_query": [
                    dict(
                        config["execute_query"][-1], operation="load_anechoic"
                    )
                ],
            }
            invalid_file = root / "invalid-grants.json"
            with open(
                invalid_file, "x", encoding="utf-8", opener=private_file
            ) as file:
                json.dump(invalid, file)
            refused = subprocess.run(
                [binary, "--c202", socket_path, invalid_file],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                timeout=5,
            )
            assert startup_denied(refused, socket_path), refused.stderr
            check_owner_grants(binary, root, env, config, grant_cases)
        with subprocess.Popen(args, cwd=root, env=env) as process:
            try:
                wait_for_socket(process, socket_path, action="start")
                create = adapter(create_scope)
                read = adapter(ro_scope)
                write = adapter(rw_scope)

                expect_failure(
                    "database_missing", lambda: write.open_write("missing")
                )
                assert not target.exists()
                expect_failure(
                    "database_grant_denied",
                    lambda: read.open_write("wrong-mode"),
                )
                receipt = create.provision_database("create")
                assert receipt == {
                    "database": "project",
                    "invocation_id": "create",
                    "server_instance": server_instance,
                }
                original = target.stat()
                expect_failure(
                    "database_exists",
                    lambda: create.provision_database("repeat-create"),
                )
                assert (target.stat().st_dev, target.stat().st_ino) == (
                    original.st_dev,
                    original.st_ino,
                )

                ro = read.open_read("open-read")
                rw = write.open_write("open-write")
                assert (
                    ro.mode == "RO"
                    and rw.mode == "RW"
                    and ro.connection_id != rw.connection_id
                )
                assert (
                    read.open_read("reopen-read").connection_id
                    == ro.connection_id
                )
                assert (
                    write.open_write("reopen-write").connection_id
                    == rw.connection_id
                )
                if with_sql:
                    check_foreign_owner(
                        socket_path, caller_token, write, rw, rw_sql
                    )
                    adapter(secondary_create).provision_database(
                        "create-secondary"
                    )
                    check_sql(
                        read,
                        write,
                        ro,
                        rw,
                        ro_sql,
                        rw_sql,
                        batch,
                        second,
                        adapter,
                        rw_scope,
                        socket_path,
                        root,
                        settlement_cases,
                    )
                    write.write_sql(
                        rw,
                        "before-restart",
                        "tx-before-restart",
                        "INSERT INTO demo VALUES (17)",
                        context=rw_sql,
                    )
                    # Leave a committed WAL for the next process to recover.
                    assert target.with_suffix(".duckdb.wal").is_file()
                    process.kill()
                    process.wait(timeout=5)
            finally:
                stop(process)

        if with_sql:
            socket_path.unlink()
            server_instance = str(uuid.uuid4())
            config["server_instance"] = server_instance
            with grants_file.open("w", encoding="utf-8") as file:
                json.dump(config, file)
            with subprocess.Popen(args, cwd=root, env=env) as restarted:
                try:
                    wait_for_socket(restarted, socket_path, action="restart")
                    read = adapter(ro_scope)
                    recovered = read.open_read("recovered-ro")
                    assert recovered.connection_id != ro.connection_id
                    result = read.read_sql(
                        recovered,
                        "read-recovered",
                        "SELECT id FROM demo ORDER BY id",
                        context=ro_sql,
                    )
                    assert result["data"]["rows"] == [[7], [8], [10], [17]]
                finally:
                    stop(restarted)


def check_read_only_sql(read, ro, ro_scope):
    assert read.read_sql(
        ro,
        "ro-query",
        "SELECT id FROM demo WHERE id = ?",
        [7],
        context=ro_scope,
    )["data"] == {"column_names": ["id"], "rows": [[7]]}
    assert read.read_sql(
        ro, "zero-rows", "SELECT id FROM demo WHERE FALSE", context=ro_scope
    )["data"] == {"column_names": ["id"], "rows": []}
    assert read.read_sql(
        ro,
        "cte-select",
        "/* query */ WITH q AS (SELECT id FROM demo) SELECT * FROM q",
        context=ro_scope,
    )["data"]["rows"] == [[7]]
    for index, sql in enumerate(
        (
            "INSERT INTO demo VALUES (99)",
            "UPDATE demo SET id = 99",
            "DELETE FROM demo",
            "ALTER TABLE demo ADD COLUMN extra INTEGER",
            "CREATE TABLE refused (id INTEGER)",
            "DROP TABLE demo",
            "WITH q AS (SELECT 99 AS id) INSERT INTO demo SELECT id FROM q",
            "SELECT 1; SELECT 2",
        )
    ):
        invocation = f"read-refusal-{index}"
        try:
            read.read_sql(ro, invocation, sql, context=ro_scope)
        except DatabaseCallError as exc:
            assert (
                exc.code == "invalid_input" and exc.invocation_id == invocation
            )
            assert (
                exc.reply["error"]["message"]
                == "RO requires one valid SELECT statement"
            )
        else:
            raise AssertionError(f"RO accepted non-SELECT case {index}")
    assert read.read_sql(
        ro, "after-refusals", "SELECT * FROM demo", context=ro_scope
    )["data"] == {
        "column_names": ["id"],
        "rows": [[7]],
    }


def check_settlement_cases(
    statement,
    rw,
    batch,
    adapter,
    rw_open_scope,
    socket_path,
    root,
    settlement_cases,
):
    # Lean supplies both the reply variation and the expected adapter verdict.
    for case in settlement_cases:
        name = case["name"]
        relay_path = root / "abort-relay.sock"
        invocation = "relay-rollback-" + name
        transaction = "tx-" + invocation
        relay = AbortRelay(
            relay_path,
            socket_path,
            invocation,
            transaction,
            rw.connection_id,
            case,
        )
        thread = threading.Thread(
            target=relay.serve_forever,
            kwargs={"poll_interval": 0.05},
            daemon=True,
        )
        thread.start()
        try:
            via_relay = adapter(rw_open_scope, via=relay_path)
            relay_rw = via_relay.open_write("relay-open-" + name)
            assert relay_rw.connection_id == rw.connection_id
            try:
                via_relay.internal_batch(
                    relay_rw,
                    invocation,
                    transaction,
                    [
                        ("INSERT INTO demo VALUES (9)", []),
                        ("INSERT INTO demo VALUES (7)", []),
                    ],
                    batch_context=batch,
                )
            except DatabaseOutcomeUnknown:
                observed = "outcome_unknown"
            except DatabaseCallError as exc:
                assert exc.code == "transaction_aborted", (name, exc.code)
                observed = "confirmed_abort"
            else:
                raise AssertionError(
                    f"{name}: an abort produced a success reply"
                )
            assert relay.failures == [], (name, relay.failures)
            assert relay.confirmed_reply is not None, name
            assert observed == case["expected"], (
                name,
                observed,
                case["expected"],
            )
            assert relay.forward_attempts == case["attempts"], (
                name,
                relay.forward_attempts,
            )
        finally:
            relay.shutdown()
            relay.server_close()
            thread.join(timeout=5)
            relay_path.unlink()
        assert statement(
            "check-relay-rollback-" + name, "SELECT id FROM demo ORDER BY id"
        )["rows"] == [[7], [8]], name
    if settlement_cases:
        print(
            f"PASS {len(settlement_cases)} Lean-generated C209 settlement cases"
        )


def check_sql(
    read,
    write,
    ro,
    rw,
    ro_scope,
    rw_scope,
    batch,
    second,
    adapter,
    rw_open_scope,
    socket_path,
    root,
    settlement_cases,
):
    def statement(tag, sql, parameters=()):
        reply = write.write_sql(
            rw, tag, "tx-" + tag, sql, parameters, context=rw_scope
        )
        assert reply["outcome"]["settlement"] == "committed"
        assert len(reply["results"]) == 1
        return reply["results"][0]

    assert (
        statement("create-table", "CREATE TABLE demo (id INTEGER PRIMARY KEY)")
        is None
    )
    assert statement(
        "insert", "INSERT INTO demo VALUES (?) RETURNING id", [7]
    )["rows"] == [[7]]
    assert statement("rw-query", "SELECT id FROM demo")["rows"] == [[7]]
    check_read_only_sql(read, ro, ro_scope)

    results = write.internal_batch(
        rw,
        "batch",
        "tx-batch",
        [
            ("INSERT INTO demo VALUES (8)", []),
            ("SELECT id FROM demo ORDER BY id", []),
        ],
        batch_context=batch,
    )["results"]
    assert results == [None, {"column_names": ["id"], "rows": [[7], [8]]}]
    singleton = write.internal_batch(
        rw,
        "singleton-batch",
        "tx-singleton-batch",
        [
            ("SELECT count(*) AS n FROM demo", []),
        ],
        batch_context=batch,
    )
    assert singleton["results"] == [{"column_names": ["n"], "rows": [[2]]}]
    try:
        write.internal_batch(
            rw,
            "rollback",
            "tx-rollback",
            [
                ("INSERT INTO demo VALUES (9)", []),
                ("INSERT INTO demo VALUES (7)", []),
            ],
            batch_context=batch,
        )
    except DatabaseCallError as exc:
        assert exc.code == "transaction_aborted"
        assert exc.reply["invocation_id"] == "rollback"
        assert exc.reply["error"]["connection_id"] == rw.connection_id
        assert exc.reply["error"]["transaction_id"] == "tx-rollback"
    else:
        raise AssertionError("Expected verified transaction abort")
    assert statement("check-rollback", "SELECT id FROM demo ORDER BY id")[
        "rows"
    ] == [[7], [8]]

    check_settlement_cases(
        statement,
        rw,
        batch,
        adapter,
        rw_open_scope,
        socket_path,
        root,
        settlement_cases,
    )
    large = write.internal_batch(
        rw,
        "large-result",
        "tx-large-result",
        [
            ("INSERT INTO demo VALUES (10)", []),
            ("SELECT repeat('x', 9000000)", []),
        ],
        batch_context=batch,
    )
    assert large["outcome"]["settlement"] == "committed"
    assert large["results"][0] is None and large["results"][1]["rows"] == [
        ["x" * 9_000_000]
    ]
    assert statement(
        "check-large-result-commit", "SELECT id FROM demo WHERE id = 10"
    )["rows"] == [[10]]
    expect_failure(
        "database_grant_denied",
        lambda: write.internal_batch(
            rw,
            "wrong-batch-grant",
            "tx-wrong-batch",
            [("SELECT 1", []), ("SELECT 2", [])],
            batch_context=replace(batch, authority_ref="unissued-batch"),
        ),
    )
    try:
        statement(
            "multi-statement",
            "INSERT INTO demo VALUES (9); SELECT id FROM demo",
        )
    except DatabaseCallError as exc:
        assert exc.code in ("invalid_input", "transaction_aborted"), exc.code
    else:
        raise AssertionError(
            "Ordinary RW unexpectedly accepted two statements"
        )
    assert statement(
        "check-single-limit", "SELECT count(*) FROM demo WHERE id = 9"
    )["rows"] == [[0]]
    try:
        statement("caller-commit", "COMMIT")
    except DatabaseCallError as exc:
        assert exc.code in ("invalid_input", "transaction_aborted"), exc.code
    else:
        raise AssertionError(
            "Ordinary RW unexpectedly accepted caller transaction control"
        )

    escaped = str(second).replace("'", "''")
    statement("attach", f"ATTACH '{escaped}' AS other_local")
    statement(
        "create-other", "CREATE TABLE other_local.main.note (id INTEGER)"
    )
    statement("write-other", "INSERT INTO other_local.main.note VALUES (42)")
    assert statement("read-other", "SELECT id FROM other_local.main.note")[
        "rows"
    ] == [[42]]


def private_file(path, flags):
    return os.open(path, flags, 0o600)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--sql", action="store_true")
    parser.add_argument(
        "--project-copy",
        type=Path,
        help="isolated Git archive copy (DB acceptance)",
    )
    parser.add_argument(
        "--lean", type=Path, help="Lean executable required for --project-copy"
    )
    parser.add_argument(
        "--settlement-cases",
        type=Path,
        help="pre-generated JSON for standalone checks only",
    )
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    if args.project_copy is not None:
        if args.lean is None or args.settlement_cases is not None:
            parser.error(
                "--project-copy requires --lean and does not accept --settlement-cases"
            )
        args.project_copy = validate_project_copy(args.project_copy)
        cases, grants = generate_settlement_cases(
            args.lean.resolve(strict=True), args.project_copy
        )
    else:
        if args.lean is not None:
            parser.error("--lean is only used with --project-copy")
        cases, grants = (
            read_settlement_cases(args.settlement_cases)
            if args.settlement_cases
            else ((), ())
        )
    check(
        binary,
        with_sql=args.sql or bool(cases),
        project_copy=args.project_copy,
        settlement_cases=cases,
        grant_cases=grants,
    )
    if args.project_copy is not None:
        print("C202/C209 copied-project DB canary passed")
    else:
        print(
            "C202/C209 lifecycle and SQL checks passed"
            if args.sql or cases
            else "C202/C209 lifecycle process checks passed"
        )
