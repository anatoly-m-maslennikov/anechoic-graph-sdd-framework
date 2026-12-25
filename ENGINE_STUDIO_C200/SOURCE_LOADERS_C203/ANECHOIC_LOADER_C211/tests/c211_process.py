"""Standalone C211/C209/C202 functional check on a disposable native database.

From an isolated Git archive: python c211_process.py PATH_TO_C202_BINARY
Uses real C30-derived parsing and C202/C209, with a fixture File Adapter.
"""

import argparse
import http.client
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
from contextlib import contextmanager
from dataclasses import replace
from functools import partial
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict
from watchdog.observers.polling import PollingObserver

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209._c209 import (
    AdmissionContext,
    BatchAdmissionContext,
    C209Adapter,
    DatabaseCallError,
)
from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203._watcher_changes import (
    anechoic_changes,
)
from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic import (
    Capture,
    CapturedChange,
    Change,
    LoadRequest,
    PipelineReply,
    Removed,
    Scope,
    StagedAtom,
    WatcherAdmission,
    load_anechoic,
)
from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._capture import (
    capture_carriers,
)
from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._file_capture import (
    FileCapture,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.watch.source_watcher__pub import (
    SourceWatcher,
)

ROOT = Path(__file__).resolve().parents[4]
C211_ATOMS = (
    ROOT
    / "_anechoic_anechoic/ENGINE_STUDIO_C200"
    / "SOURCE_LOADERS_C203/ANECHOIC_LOADER_C211/_SWE"
)


class _Credential(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    socket_path: Path
    instance_id: str
    component: Literal["C209"]
    token: str
    operations: tuple[str, ...]


class UnixHttp(http.client.HTTPConnection):
    def __init__(self, path):
        super().__init__("localhost", timeout=10)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(str(self.path))


class DropRelay(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True

    def __init__(self, path, upstream, invocation):
        self.upstream = upstream
        self.invocation = invocation
        self.forwards = 0
        self.settled = False
        self.failures = []
        super().__init__(str(path), DropHandler)


class DropHandler(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            line = self.rfile.readline()
            if not line:
                return
            method, route, _ = line.decode("ascii").split(" ", 2)
            headers = {}
            while True:
                line = self.rfile.readline()
                if line in (b"\r\n", b"\n"):
                    break
                key, value = line.decode("latin-1").split(":", 1)
                headers[key.strip()] = value.strip()
            payload = self.rfile.read(int(headers["Content-Length"]))
            request = json.loads(payload)
            target = request.get("invocation_id") == self.server.invocation
            if target:
                assert route == "/execute_query" and method == "POST"
                self.server.forwards += 1
            upstream = UnixHttp(self.server.upstream)
            try:
                upstream.request(method, route, body=payload, headers=headers)
                reply = upstream.getresponse()
                body = reply.read()
                if target:
                    assert reply.status == 200, (reply.status, body)
                    assert (
                        json.loads(body)["outcome"]["settlement"]
                        == "committed"
                    )
                    self.server.settled = True
                    return
                response = (
                    f"HTTP/1.1 {reply.status} {reply.reason}\r\n"
                    f"Content-Type: application/json\r\nContent-Length: {len(body)}\r\n"
                    "Connection: close\r\n\r\n"
                ).encode() + body
                self.wfile.write(response)
            finally:
                upstream.close()
        except Exception as exc:
            self.server.failures.append(exc)


def _ddl(name):
    matching = list(C211_ATOMS.glob(f"{name}-SWE-TABLE_DDL--*.md"))
    assert len(matching) == 1, matching
    text = matching[0].read_text(encoding="utf-8")
    assert "status: active" in text
    sql = text.split("\n## Formal DDL\n", 1)[1].strip()
    assert sql.startswith("```sql\n") and sql.endswith("\n```")
    return sql[7:-4]


def _success(reply):
    assert isinstance(reply, PipelineReply) and reply.error is None, reply
    assert (
        reply.result is not None
        and reply.confirmed_effects == reply.result.confirmed_effects
    )
    return reply.result


def _fail(code, call):
    reply = call()
    assert isinstance(reply, PipelineReply) and reply.result is None, reply
    assert reply.error is not None and reply.error.code == code, (code, reply)
    assert reply.confirmed_effects == reply.error.confirmed_effects
    return reply.error


@contextmanager
def _running_server(binary, root, sock, grants_file):
    env = {
        **os.environ,
        "ANECHOIC_C202_RUNTIME_TOKEN": secrets.token_urlsafe(32),
    }
    with subprocess.Popen(
        [str(binary), "--c202", str(sock), str(grants_file)], cwd=root, env=env
    ) as process:
        try:
            deadline = time.monotonic() + 8
            while not sock.exists():
                if process.poll() is not None or time.monotonic() > deadline:
                    raise RuntimeError(
                        f"C202 failed to start: {process.poll()}"
                    )
                time.sleep(0.03)
            yield
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)


def _install_schema(installer, schema):
    installer_writer = installer.open_write("installer-writer")
    installer.write_sql(
        installer_writer,
        "ddl-schema",
        "ddl-schema-tx",
        "CREATE SCHEMA IF NOT EXISTS anechoic_loader",
        context=schema,
    )
    for number, name in enumerate(("AN-S-5855", "AN-S-5853", "AN-S-5865")):
        try:
            installer.write_sql(
                installer_writer,
                f"table-{number}",
                f"table-tx-{number}",
                _ddl(name),
                context=schema,
            )
        except DatabaseCallError as exc:
            raise AssertionError(
                f"active {name} DDL rejected by C202: {exc.reply}"
            ) from exc


def _fixture_load(watcher, write_adapter, writer, statement, batch):
    def capture(req, *carriers):
        return Capture(
            tuple(
                CapturedChange(change, carrier)
                for change, carrier in zip(req.changes, carriers, strict=True)
            ),
            req.covered_paths if req.phase == "foreground" else None,
        )

    def load(req, carriers, *, via=write_adapter, handle=writer):
        if callable(carriers):
            read_batch = carriers
        else:
            captured = (
                carriers
                if isinstance(carriers, Capture)
                else capture(req, *carriers)
            )

            def read_captured(_):
                return captured

            read_batch = read_captured

        return load_anechoic(
            via,
            handle,
            watcher,
            req,
            read_batch,
            statement_grant=statement,
            batch_grant=batch,
        )

    return load


def _grant(ctx, mode=None, *, token, path=None, opening=None, internal=False):
    row = {**vars(ctx), "caller": "C209", "bearer": token}
    if mode:
        row["mode"] = mode
    if path is not None:
        row["path"] = str(path)
    if opening is not None:
        row["open_authority_ref"] = opening.authority_ref
    if internal:
        row["internal_batch"] = True
    return row


def check(binary, *, model_cases=None):
    with tempfile.TemporaryDirectory(
        prefix="c211-process-", dir="/tmp"
    ) as directory:
        root = Path(directory).resolve()
        sock, database, grants_file = (
            root / "server.sock",
            root / "project.duckdb",
            root / "grants.json",
        )
        instance, server_instance, token = (
            str(uuid.uuid4()),
            str(uuid.uuid4()),
            secrets.token_urlsafe(32),
        )
        scope = Scope("c211-test", "native-test", instance)
        watcher = WatcherAdmission(scope, "watcher", ("/sources",))

        def context(operation, authority, component="C211"):
            return AdmissionContext(
                *vars(scope).values(),
                "project",
                "storage",
                "project-db",
                operation,
                authority,
                original_component=component,
            )

        create = context("provision_database", "create", "C201")
        open_rw = context("open_write", "open-rw")
        open_ro = context("open_read", "open-ro")
        schema_open = context("open_write", "schema-open", "C204")
        schema = context("prepare_schema", "schema", "C204")
        read = context("read_sql", "read")
        statement = context("load_anechoic", "load-single")
        batch = BatchAdmissionContext(
            **vars(context("load_anechoic", "load-batch"))
        )

        grant = partial(_grant, token=token)
        config = {
            "server_instance": server_instance,
            "create_database": [grant(create, path=database)],
            "open_database": [
                grant(open_rw, "RW", path=database),
                grant(open_ro, "RO", path=database),
                grant(schema_open, "RW", path=database),
            ],
            "execute_query": [
                grant(schema, "RW", opening=schema_open),
                grant(read, "RO", opening=open_ro),
                grant(statement, "RW", opening=open_rw),
                grant(batch, "RW", opening=open_rw, internal=True),
            ],
        }
        fd = os.open(grants_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(config, output)

        def credential(path):
            return _Credential(
                socket_path=path,
                instance_id=instance,
                component="C209",
                token=token,
                operations=(
                    "create_database",
                    "open_database",
                    "execute_query",
                    "execute_query_batch",
                ),
            )

        def adapter(ctx, path=sock):
            return C209Adapter(
                path,
                ctx,
                credential=credential(path),
                server_instance=server_instance,
            )

        with _running_server(binary, root, sock, grants_file):
            adapter(create).provision_database("create")
            write_adapter = adapter(open_rw)
            read_adapter = adapter(open_ro)
            writer = write_adapter.open_write("writer")
            reader = read_adapter.open_read("reader")
            _install_schema(adapter(schema_open), schema)
            sequence = 0

            def rows(sql):
                nonlocal sequence
                sequence += 1
                return read_adapter.read_sql(
                    reader, f"inspect-{sequence}", sql, context=read
                )["data"]["rows"]

            def request(attempt, generation, previous, changes, *, phase=None):
                return LoadRequest(
                    attempt,
                    scope,
                    watcher.watcher_id,
                    generation,
                    previous,
                    phase
                    or ("foreground" if previous is None else "continuous"),
                    watcher.roots,
                    tuple(changes),
                )

            load = _fixture_load(
                watcher, write_adapter, writer, statement, batch
            )
            _check_history(scope, rows, request, load)
            _check_lost_replies(
                root, sock, rows, request, load, partial(adapter, open_rw)
            )
            check_live_sources(
                root, scope, rows, write_adapter, writer, statement, batch
            )
            if model_cases is not None:
                check_model_sources(
                    model_cases,
                    root,
                    scope,
                    rows,
                    write_adapter,
                    writer,
                    statement,
                    batch,
                )


def _atom(path, header, content):
    return StagedAtom(path.rsplit("/", 1)[-1], path, header, content)


def _check_history(scope, rows, request, load):
    def state():
        return (
            rows(
                "SELECT attempt_id, status, generation, generation_no, retained "
                "FROM anechoic_loader.stg_ops_load_attempts ORDER BY attempt_id"
            ),
            rows(
                "SELECT filepath, valid_from, valid_until, filename, header, content "
                "FROM anechoic_loader.stg_atoms ORDER BY filepath, valid_from"
            ),
            rows(
                "SELECT attempt_id, filename, filepath, code, message "
                "FROM anechoic_loader.stg_ops_ingestion_issues_atoms ORDER BY attempt_id, filepath"
            ),
        )

    def parsed(sources, *, roots=None):
        return lambda req: capture_carriers(
            req,
            lambda path: sources[path].encode("utf-8"),
            enumerated_roots=roots,
        )

    first = request(
        "a1",
        "g1",
        None,
        [
            Change("created", "/sources/a.md"),
            Change("created", "/sources/b.md"),
        ],
    )
    first_carriers = parsed(
        {
            "/sources/a.md": "---\nid: A\noptional: null\n---\n## Summary\nold\n",
            "/sources/b.md": "---\nid: B\n---\n## Summary\nkeep\n",
        },
        roots=("/sources",),
    )
    result = _success(load(first, first_carriers))
    assert result.request == first and len(result.confirmed_effects) == 2
    assert result.database_commit.transaction_id == "a1/stage"
    assert result.format_issues == ()
    assert rows(
        "SELECT generation, generation_no FROM anechoic_loader.stg_ops_load_attempts "
        "WHERE status = 'done'"
    ) == [["g1", 1]]
    assert rows(
        "SELECT filepath FROM anechoic_loader.stg_atoms WHERE valid_until IS NULL "
        "ORDER BY filepath"
    ) == [["/sources/a.md"], ["/sources/b.md"]]
    stored_header = rows(
        "SELECT header FROM anechoic_loader.stg_atoms "
        "WHERE filepath = '/sources/a.md'"
    )[0][0]
    assert json.loads(stored_header)["optional"] is None

    second = request(
        "a2",
        "g2",
        "g1",
        [
            Change("changed", "/sources/a.md"),
            Change("renamed", "/sources/b.md", "/sources/moved.md"),
            Change("created", "/sources/bad.md"),
            Change("created", "/sources/model.md"),
        ],
    )
    second_carriers = parsed(
        {
            "/sources/a.md": "---\nid: A\noptional: null\n---\n## Summary\nnew\n",
            "/sources/moved.md": "---\nid: B\n---\n## Summary\nkeep\n",
            "/sources/bad.md": "---\nbroken: [\n---\n## Summary\ninvalid\n",
            "/sources/model.md": "---\nnot: a model\noptional: null\n---\n## Summary\nparseable but invalid model\n",
        }
    )
    result = _success(load(second, second_carriers))
    assert result.format_issues == ("/sources/bad.md",)
    assert rows(
        "SELECT filepath, valid_from, valid_until FROM anechoic_loader.stg_atoms "
        "ORDER BY filepath, valid_from"
    ) == [
        ["/sources/a.md", 1, 2],
        ["/sources/a.md", 2, None],
        ["/sources/b.md", 1, 2],
        ["/sources/model.md", 2, None],
        ["/sources/moved.md", 2, None],
    ]
    issue = rows(
        "SELECT code, message FROM anechoic_loader.stg_ops_ingestion_issues_atoms"
    )
    assert len(issue) == 1 and issue[0][0] == "CARRIER_INVALID"
    assert json.loads(
        rows(
            "SELECT header FROM anechoic_loader.stg_atoms "
            "WHERE filepath = '/sources/model.md'"
        )[0][0]
    ) == {"not": "a model", "optional": None}
    assert json.loads(
        rows(
            "SELECT content FROM anechoic_loader.stg_atoms "
            "WHERE filepath = '/sources/model.md'"
        )[0][0]
    ) == {"Summary": "parseable but invalid model"}
    third = request("a3", "g3", "g2", [Change("removed", "/sources/moved.md")])
    _success(load(third, [Removed("/sources/moved.md")]))
    assert rows(
        "SELECT filepath FROM anechoic_loader.stg_atoms WHERE valid_until IS NULL "
        "ORDER BY filepath"
    ) == [["/sources/a.md"], ["/sources/model.md"]]
    assert rows(
        "SELECT valid_until FROM anechoic_loader.stg_atoms WHERE filepath = '/sources/moved.md'"
    ) == [[3]]

    before = state()
    duplicate = _fail(
        "transaction_aborted", lambda: load(first, first_carriers)
    )
    assert not duplicate.confirmed_effects and state() == before
    wrong = replace(
        third,
        attempt_id="wrong",
        generation="wrong",
        scope=replace(scope, project="other"),
    )
    error = _fail(
        "invalid_input", lambda: load(wrong, [Removed("/sources/moved.md")])
    )
    assert not error.confirmed_effects and state() == before
    stale = request(
        "stale", "g4", "g1", [Change("created", "/sources/stale.md")]
    )
    error = _fail(
        "transaction_aborted",
        lambda: load(stale, [_atom("/sources/stale.md", {}, {})]),
    )
    assert len(error.confirmed_effects) == 2 and not error.additional_errors
    assert rows(
        "SELECT status, generation FROM anechoic_loader.stg_ops_load_attempts "
        "WHERE attempt_id = 'stale'"
    ) == [["failed", None]]
    assert (
        rows(
            "SELECT filepath FROM anechoic_loader.stg_atoms WHERE filepath = '/sources/stale.md'"
        )
        == []
    )
    bad = request(
        "bad-capture",
        "g4",
        "g3",
        [Change("created", "/sources/bad-capture.md")],
    )
    error = _fail(
        "invalid_capture",
        lambda: load(bad, [Removed("/sources/bad-capture.md")]),
    )
    assert len(error.confirmed_effects) == 2 and not error.additional_errors
    assert rows(
        "SELECT status FROM anechoic_loader.stg_ops_load_attempts "
        "WHERE attempt_id = 'bad-capture'"
    ) == [["failed"]]
    assert rows(
        "SELECT generation, retained FROM anechoic_loader.stg_ops_load_attempts "
        "WHERE status = 'done' ORDER BY generation_no"
    ) == [["g1", True], ["g2", True], ["g3", True]]


def _check_lost_replies(root, sock, rows, request, load, adapter):
    relay_path = root / "relay.sock"
    relay = DropRelay(relay_path, sock, "uncertain/stage")
    thread = threading.Thread(
        target=relay.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
    )
    thread.start()
    try:
        uncertain = request(
            "uncertain", "g4", "g3", [Change("created", "/sources/c.md")]
        )
        relay_adapter = adapter(relay_path)
        relay_writer = relay_adapter.open_write("relay-open")
        error = _fail(
            "commit_outcome_unknown",
            lambda: load(
                uncertain,
                [_atom("/sources/c.md", None, None)],
                via=relay_adapter,
                handle=relay_writer,
            ),
        )
        assert (
            len(error.confirmed_effects) == 1 and not error.additional_errors
        )
        assert relay.settled and relay.forwards == 1 and not relay.failures, (
            relay.failures
        )
    finally:
        relay.shutdown()
        relay.server_close()
        thread.join(timeout=5)
    assert rows(
        "SELECT status, generation FROM anechoic_loader.stg_ops_load_attempts "
        "WHERE attempt_id = 'uncertain'"
    ) == [["done", "g4"]]
    assert (
        rows(
            "SELECT attempt_id FROM anechoic_loader.stg_ops_load_attempts "
            "WHERE attempt_id = 'uncertain' AND status = 'failed'"
        )
        == []
    )
    assert rows(
        "SELECT filepath FROM anechoic_loader.stg_atoms "
        "WHERE filepath = '/sources/c.md' AND valid_until IS NULL"
    ) == [["/sources/c.md"]]
    null_values = rows(
        "SELECT header, content FROM anechoic_loader.stg_atoms "
        "WHERE filepath = '/sources/c.md'"
    )
    assert null_values == [["null", "null"]]

    marker_path = root / "marker-relay.sock"
    marker_relay = DropRelay(marker_path, sock, "uncertain-marker/failed")
    marker_thread = threading.Thread(
        target=marker_relay.serve_forever,
        kwargs={"poll_interval": 0.02},
        daemon=True,
    )
    marker_thread.start()
    try:
        marker_adapter = adapter(marker_path)
        marker_writer = marker_adapter.open_write("marker-open")
        marker = request(
            "uncertain-marker",
            "g5",
            "g4",
            [Change("created", "/sources/no.md")],
        )
        error = _fail(
            "invalid_capture",
            lambda: load(
                marker,
                [Removed("/sources/no.md")],
                via=marker_adapter,
                handle=marker_writer,
            ),
        )
        assert error.is_unknown
        assert [item.code for item in error.additional_errors] == [
            "commit_outcome_unknown"
        ]
        assert [item.transaction_id for item in error.confirmed_effects] == [
            "uncertain-marker/start"
        ]
        assert (
            marker_relay.settled
            and marker_relay.forwards == 1
            and not marker_relay.failures
        )
    finally:
        marker_relay.shutdown()
        marker_relay.server_close()
        marker_thread.join(timeout=5)
    assert rows(
        "SELECT status, generation FROM anechoic_loader.stg_ops_load_attempts "
        "WHERE attempt_id = 'uncertain-marker'"
    ) == [["failed", None]]
    assert rows(
        "SELECT name, value FROM duckdb_settings() WHERE name IN "
        "('autoload_known_extensions', 'autoinstall_known_extensions') ORDER BY name"
    ) == [
        ["autoinstall_known_extensions", "false"],
        ["autoload_known_extensions", "false"],
    ]


def check_live_sources(root, scope, rows, adapter, writer, statement, batch):
    project = root / "watched-project"
    atoms, implementations = project / "atoms", project / "src"
    atoms.mkdir(parents=True)
    implementations.mkdir()
    artifact = C211_ATOMS / "AN-S-5352-SWE-DECLARED_PACKAGE--load-anechoic.md"
    authored = artifact.read_bytes()
    source = atoms / artifact.name
    source.write_bytes(authored)
    admission = WatcherAdmission(scope, "real-shared-watcher", (str(atoms),))
    watch = SourceWatcher(
        project,
        atoms,
        implementation_root=implementations,
        observer_factory=lambda: PollingObserver(timeout=0.05),
    )

    def load(attempt, generation, previous, changes):
        request = LoadRequest(
            attempt,
            scope,
            admission.watcher_id,
            generation,
            previous,
            "foreground" if previous is None else "continuous",
            admission.roots,
            changes,
        )
        return load_anechoic(
            adapter,
            writer,
            admission,
            request,
            statement_grant=statement,
            batch_grant=batch,
        )

    def await_changes(predicate):
        events = []
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            events.extend(watch.changes(timeout=0.1))
            changes = anechoic_changes(project, admission.roots, events)
            if predicate(changes):
                return changes, events
        raise AssertionError(f"No expected watcher event: {events!r}")

    watch.start()
    try:
        error = _fail(
            "invalid_capture",
            lambda: load("missed-source", "missed", None, ()),
        )
        assert len(error.confirmed_effects) == 2
        paths = FileCapture(admission).initial_paths()
        assert paths == (str(source),)
        first = _success(
            load(
                "watched-initial",
                "g5",
                None,
                tuple(Change("created", path) for path in paths),
            )
        )
        assert first.database_commit.transaction_id == "watched-initial/stage"
        (implementations / "ignored.md").write_text("Not an ANECHOIC source\n")
        evidence = "    retained code\n\nfirst line  \nsecond line  "
        source.write_bytes(
            authored.rstrip(b"\n")
            + f"\n\n## Fixture Evidence\n\n{evidence}\n".encode()
        )
        updated, _ = await_changes(
            lambda events: Change("changed", str(source)) in events
        )
        assert all(
            str(implementations) not in path
            for event in updated
            for path in event.paths
        )
        second = _success(
            load("watched-edit", "g6", first.request.generation, updated)
        )
        dest = atoms / "moved.md"
        source.rename(dest)
        moved, _ = await_changes(
            lambda events: Change("renamed", str(source), str(dest)) in events
        )
        third = _success(
            load("watched-move", "g7", second.request.generation, moved)
        )
        assert third.database_commit.transaction_id == "watched-move/stage"
        history = rows(
            "SELECT filename, header, content, valid_from, valid_until "
            "FROM anechoic_loader.stg_atoms WHERE valid_from >= 5 ORDER BY valid_from"
        )
        assert [(name, start, end) for name, _, _, start, end in history] == [
            (source.name, 5, 6),
            (source.name, 6, 7),
            (dest.name, 7, None),
        ]
        headers = [json.loads(header) for _, header, _, _, _ in history]
        assert headers[0] == headers[1] == headers[2]
        assert headers[0]["atom_id"] == "AN-S-5352"
        assert headers[0]["container"]["component"] == "C211"
        assert headers[0]["context"]["template"] == "declared_package"
        assert (
            headers[0]["state"]["status"] == "active"
            and "Identity" not in headers[0]
        )
        original, edited, renamed = (
            json.loads(content) for _, _, content, _, _ in history
        )
        assert original["Summary"] == "load_anechoic"
        assert original["Formal Solution"].startswith("```lean\n@[endpoint]\n")
        assert "def load_anechoic" in original["Formal Solution"]
        assert "Fixture Evidence" not in original
        assert edited == renamed == {**original, "Fixture Evidence": evidence}
    finally:
        watch.close()


def check_model_sources(
    path, root, scope, rows, adapter, writer, statement, batch
):
    document = json.loads(path.read_text(encoding="utf-8"))
    assert document["schema"] == "c211-load-cases/v1"
    vectors = [
        case for case in document["cases"] if "c213_model_accepts" in case
    ]
    assert {case["name"]: case["c213_model_accepts"] for case in vectors} == {
        "model_valid_decision": True,
        "model_revision_zero": False,
        "model_missing_id": False,
    }
    atoms = root / "model-boundary-atoms"
    atoms.mkdir()
    expected = {}
    for case in vectors:
        source = atoms / (case["name"] + ".md")
        carrier = case["capture"]["changes"][0]["carrier"]
        assert carrier["kind"] == "parsed"
        header, content = carrier["header"], carrier["content"]
        sections = "\n\n".join(
            f"## {name}\n\n{body}" for name, body in content.items()
        )
        source.write_text(
            f"---\n{json.dumps(header)}\n---\n\n{sections}\n", encoding="utf-8"
        )
        expected[str(source)] = (header, content)
    watcher = WatcherAdmission(scope, "model-boundary-watcher", (str(atoms),))
    discovered = FileCapture(watcher).initial_paths()
    assert set(discovered) == set(expected)
    request = LoadRequest(
        "model-boundary",
        scope,
        watcher.watcher_id,
        "model-boundary",
        None,
        "foreground",
        watcher.roots,
        tuple(Change("created", path) for path in discovered),
    )
    committed = _success(
        load_anechoic(
            adapter,
            writer,
            watcher,
            request,
            statement_grant=statement,
            batch_grant=batch,
        )
    )
    assert (
        not committed.format_issues
        and committed.database_commit.transaction_id == "model-boundary/stage"
    )
    observed = rows(
        "SELECT filepath, header, content FROM anechoic_loader.stg_atoms WHERE valid_until IS NULL"
    )
    assert len(observed) == len(expected)
    assert {
        path: (json.loads(header), json.loads(content))
        for path, header, content in observed
    } == expected
    assert rows(
        "SELECT count(*) FROM anechoic_loader.stg_ops_ingestion_issues_atoms "
        "WHERE attempt_id = 'model-boundary'"
    ) == [[0]]
    print(
        f"PASS {len(vectors)} generated C213 Model inputs through native C211 staging"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument(
        "--model-cases", type=Path, help="fresh JSON from C211LoadCases.lean"
    )
    args = parser.parse_args()
    if (ROOT / ".git").exists():
        parser.error("Run the canary from an isolated Git archive copy")
    check(args.binary.resolve(strict=True), model_cases=args.model_cases)
    print("C211 real-process functional checks passed")
