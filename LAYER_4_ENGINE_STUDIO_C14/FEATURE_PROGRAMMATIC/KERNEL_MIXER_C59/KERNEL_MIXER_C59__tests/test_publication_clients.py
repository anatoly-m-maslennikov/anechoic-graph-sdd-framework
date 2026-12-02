"""Independent clients must read the admitted Project during publication."""

import json
from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import ExitStack, closing, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier, Event, Thread
from time import monotonic, sleep
from types import SimpleNamespace
from uuid import uuid4

import httpx2
import pytest
import uvicorn
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_process_client__pub import (
    capture_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.lifecycle_capture_wire__pub import (
    lifecycle_capture_records,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.capture_staging__shared import (
    prepare_capture_staging,
    stage_capture,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    REBUILD_PUBLICATION_PATH,
    RebuildPublication,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__tests import (
    test_project_publication as publication_fixture,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_process import create_app
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_query.query_database import (
    sql_read,
    sql_write,
)

_GRANT = "test-publication-writer"
_PAUSE_LIMIT = 15


@pytest.fixture(params=["disk", "memory"])
def project_pair(tmp_path, monkeypatch, request):
    monkeypatch.delenv("ANECHOIC_C61_CAPTURE_BIN", raising=False)
    with ExitStack() as stack:
        yield (
            publication_fixture._project(
                tmp_path / "a",
                stack,
                admit_reference=False,
                storage=request.param,
            ),
            publication_fixture._project(
                tmp_path / "b", stack, admit_reference=True
            ),
        )


@contextmanager
def _serve(owner):
    with TemporaryDirectory(dir="/tmp", prefix="an4184-") as directory:
        socket = str(Path(directory) / "kernel.sock")
        server = uvicorn.Server(
            uvicorn.Config(
                create_app(owner, write_grant=_GRANT),
                uds=socket,
                log_level="error",
                lifespan="off",
            )
        )
        thread = Thread(target=server.run, daemon=True)
        thread.start()
        try:
            deadline = monotonic() + 5
            while (
                not server.started
                and thread.is_alive()
                and monotonic() < deadline
            ):
                sleep(0.01)
            assert server.started, "Kernel UDS did not start"
            yield socket
        finally:
            server.should_exit = True
            thread.join(5)
            assert not thread.is_alive(), "Kernel UDS did not stop"


def _client(socket):
    return httpx2.Client(
        transport=httpx2.HTTPTransport(uds=socket),
        base_url="http://kernel.test",
        timeout=_PAUSE_LIMIT,
    )


def _read(client, instance, sql):
    response = client.post(
        "/database/read", json={"instance_id": instance, "sql": sql}
    )
    response.raise_for_status()
    return response.json()


def _query(client, instance, label):
    return _read(
        client,
        instance,
        f"SELECT '{label}', generation::VARCHAR, model_sha256, "
        "(SELECT count(*) FROM main.atoms WHERE reference = 'AN-S-3') "
        "FROM ops.source_generations WHERE scope = 'atoms'",
    )


def _assert_sql_admission(client, instance):
    for sql in ("SELECT 1; SELECT 2", "DELETE FROM main.atoms"):
        assert _read(client, instance, sql)["error"]["code"] == "query_error"
    assert _read(
        client, instance, "SELECT current_setting('enable_external_access')"
    ) == {"result": {"rows": [[False]]}}


def _assert_lifecycle_readback(client, instance, owner):
    model = owner._inputs.model_generation[1]
    assert _read(
        client,
        instance,
        "SELECT json_extract_string(legacy.model, '$.model_sha256'), current.model_sha256, "
        "current.instance_id, legacy.id = structure.generation, "
        "(SELECT count(*) FROM main.mrt_project_structure WHERE component_id = 'C00'), "
        "(SELECT count(*) FROM main.work_journal), (SELECT count(*) FROM ops.work_journal) "
        "FROM main.int_lifecycle_generation legacy, ontology.applicable_model current, "
        "mrt.project_structure structure WHERE structure.component_id = 'C00'",
    ) == {"result": {"rows": [[model, model, instance, True, 1, 0, 0]]}}
    if owner._owner()._database_path is None:
        assert _read(
            client,
            instance,
            "SELECT count(*) FROM journal_store.main.work_journal",
        ) == {"result": {"rows": [[0]]}}
        assert (
            _read(
                client,
                instance,
                "SELECT * FROM journal_store.ontology.applicable_model",
            )["error"]["code"]
            == "query_error"
        )


def _write(client, instance, *, grant=None):
    return client.post(
        "/database/write",
        json={
            "instance_id": instance,
            "statements": [
                {
                    "sql": "CREATE TABLE main.client_write_control (id INTEGER)",
                    "parameters": [],
                }
            ],
        },
        headers={"Authorization": f"Bearer {grant}"} if grant else {},
    )


def _publish(client, generation):
    return client.post(
        REBUILD_PUBLICATION_PATH,
        json={"generation": generation},
        headers={"Authorization": f"Bearer {_GRANT}"},
    )


def _upload(owner):
    store = owner._owner()
    generation = str(uuid4())
    submission = RebuildPublication(
        instance_id=owner.selection.instance_id,
        model_pin=owner._inputs.model_generation,
        atom_epoch=owner._capture_epoch,
        graph_epoch=owner._realization_epoch,
        target="all",
        selection=None,
        has_graph=True,
        has_capture=True,
    )

    def frames():
        yield (
            json.dumps(publication_fixture._graph(owner, store)) + "\n"
        ).encode()
        capture = capture_project(owner.selection)
        for record in lifecycle_capture_records(capture):
            yield (json.dumps(record) + "\n").encode()
        yield b"null\n"

    def execute(statements):
        for statement in statements:
            store._connection.execute(statement["sql"], statement["parameters"])

    writer = SimpleNamespace(execute=execute)
    prepare_capture_staging(writer)
    stage_capture(writer, generation, submission.model_dump_json(), frames())
    return generation


def _paused_reads(clients, foreign_instance, instance, executor, entered):
    for client in clients:
        assert client.get("/health").json()["instance_id"] == instance
        denied = _query(client, foreign_instance, "foreign")
        assert denied["error"]["message"] == "Invalid lifecycle SQL binding"

    readers = [
        executor.submit(_query, client, instance, f"client-{index}")
        for index, client in enumerate(clients)
    ]
    entered.wait(5)
    completed, _ = wait(readers, timeout=2)
    return readers, len(completed)


@pytest.mark.parametrize(
    "separate_reader",
    [False, True],
    ids=["current-kernel", "separate-reader-control"],
)
def test_two_kernel_clients_read_committed_generation_during_rollback(
    project_pair, monkeypatch, separate_reader
):
    owner, other = project_pair
    instance = owner.selection.instance_id
    other_db = other._owner()._connection
    other_generation = publication_fixture._admitted(other_db)
    new_atom = owner.selection.control_root / "AN-S-3--candidate.md"
    new_atom.write_text(
        "---\nidentity: {atom_id: AN-S-3}\n"
        "context: {container: {component: C00}}\n"
        "state: {status: active, version: 1}\n---\n\n## Summary\n\nCandidate\n"
    )
    generation = _upload(owner)
    staged, release, write_entered = Event(), Event(), Event()
    entered = Barrier(3)
    stage, select, write = (
        owner._stage_atom_capture,
        sql_read._select,
        sql_write._write_batch,
    )

    def pause_then_abort(store, *args, **kwargs):
        stage(store, *args, **kwargs)
        assert store._connection.execute(
            "SELECT reference FROM main.atoms WHERE reference = 'AN-S-3'"
        ).fetchall() == [("AN-S-3",)]
        staged.set()
        assert release.wait(_PAUSE_LIMIT), "Test did not release admission"
        raise ValueError("paused candidate aborted")

    def read_cursor():
        return closing(owner._owner()._connection.cursor())

    def observe_query(database, sql):
        if staged.is_set() and not release.is_set():
            entered.wait(5)
        return select(read_cursor if separate_reader else database, sql)

    def observe_write(database, statements):
        write_entered.set()
        return write(database, statements)

    monkeypatch.setattr(sql_write, "_write_batch", observe_write)
    monkeypatch.setattr(owner, "_stage_atom_capture", pause_then_abort)
    monkeypatch.setattr(sql_read, "_select", observe_query)
    with _serve(owner) as socket, ExitStack() as stack:
        clients = [stack.enter_context(_client(socket)) for _ in range(2)]
        writer = stack.enter_context(_client(socket))
        next_writer = stack.enter_context(_client(socket))
        executor = stack.enter_context(ThreadPoolExecutor(max_workers=4))
        _assert_sql_admission(clients[0], instance)
        _assert_lifecycle_readback(clients[0], instance, owner)
        assert _write(next_writer, instance).status_code == 403
        assert (
            _write(
                next_writer, other.selection.instance_id, grant=_GRANT
            ).status_code
            == 403
        )
        expected = [
            _query(client, instance, f"client-{index}")
            for index, client in enumerate(clients)
        ]
        assert expected == [
            {
                "result": {
                    "rows": [
                        [
                            f"client-{index}",
                            result["result"]["rows"][0][1],
                            owner._inputs.model_generation[1],
                            0,
                        ]
                    ]
                }
            }
            for index, result in enumerate(expected)
        ]
        publication = executor.submit(_publish, writer, generation)
        try:
            assert staged.wait(5), "Candidate never reached staged admission"
            pending_write = executor.submit(
                _write, next_writer, instance, grant=_GRANT
            )
            assert write_entered.wait(5), (
                "Authorized writer never reached Kernel SQL worker"
            )
            readers, completed = _paused_reads(
                clients,
                other.selection.instance_id,
                instance,
                executor,
                entered,
            )
            assert not pending_write.done(), (
                "Write completed while rebuild was paused"
            )
        finally:
            release.set()
        response = publication.result(5)
        assert response.status_code == 400
        assert response.json()["error"]["message"] == "paused candidate aborted"
        actual = [future.result(5) for future in readers]
        assert actual == expected
        for index, client in enumerate(clients):
            assert (
                _query(client, instance, f"client-{index}") == expected[index]
            )
        assert publication_fixture._admitted(other_db) == other_generation
        assert completed == len(clients), (
            f"{completed}/{len(clients)} Kernel clients read before rollback "
            "despite both requests reaching Kernel SQL workers"
        )
        assert pending_write.result(5).json() == {"result": {"executed": 1}}
        assert _read(
            clients[0], instance, "SELECT code FROM ops.runtime_diagnostics"
        ) == {"result": {"rows": [["ValueError"]]}}
        monkeypatch.setattr(owner, "_stage_atom_capture", stage)
        assert (
            _publish(writer, generation).json()["result"]["status"] == "ready"
        )
        _assert_lifecycle_readback(clients[1], instance, owner)
        for index, client in enumerate(clients):
            observed = _query(client, instance, f"client-{index}")
            assert observed == {
                "result": {
                    "rows": [
                        [
                            f"client-{index}",
                            generation,
                            owner._inputs.model_generation[1],
                            1,
                        ]
                    ]
                }
            }
        assert _read(
            clients[0], instance, "SELECT code FROM ops.runtime_diagnostics"
        ) == {"result": {"rows": []}}
