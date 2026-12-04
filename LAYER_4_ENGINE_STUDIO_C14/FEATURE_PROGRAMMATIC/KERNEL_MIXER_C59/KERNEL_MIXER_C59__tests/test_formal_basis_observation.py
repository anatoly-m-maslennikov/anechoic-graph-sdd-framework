"""Keep a refused formal publication explicit and attributable to its owner."""

import os
from threading import RLock, Thread
from unittest.mock import Mock

import pytest
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    StaleProjectionBasis,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59 import atom_publication
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime import (
    formal_binding_publication as formal,
)
from starlette.applications import Starlette
from starlette.testclient import TestClient


class Record:
    def __init__(self, **fields):
        self.__dict__.update(fields)


@pytest.mark.parametrize(
    "pending,reason", [(False, "pending_basis"), (True, "stale_basis")]
)
def test_formal_refusal_reaches_http_once_after_owner_locks(
    monkeypatch, pending, reason
):
    owner_lock, store_lock = RLock(), RLock()
    publish = Mock(side_effect=StaleProjectionBasis("private detail"))
    store = Record(
        _lock=store_lock,
        _connection=object(),
        _result_sessions=Record(publish=publish),
    )
    owner = Record(
        _interface_lock=owner_lock,
        _realization_options=None,
        _owner=lambda: store,
    )
    selection = Record(structure_snapshot=None)
    monkeypatch.setattr(
        formal, "_admit_candidate", lambda *_: ("private", "digest")
    )
    monkeypatch.setattr(formal, "_pending", lambda *_: pending)

    def receive(*_):
        return formal.publish_formal_binding(
            owner, object(), selection, object(), object(), object()
        )

    monkeypatch.setattr(
        atom_publication,
        "read_capture_upload",
        lambda _database, _generation, callback: callback(b"", object()),
    )

    def record(message, *args, **_kwargs):
        observed = []

        def probe():
            for lock in (owner_lock, store_lock):
                acquired = lock.acquire(blocking=False)
                observed.append(acquired)
                if acquired:
                    lock.release()

        thread = Thread(target=probe)
        thread.start()
        thread.join()
        assert observed == [True, True]
        captured.append(message % args)

    captured = []
    monkeypatch.setattr(atom_publication._LOG, "warning", record)
    route = atom_publication._publication_route(
        "/formal", receive, owner, object(), lambda _: True
    )
    with TestClient(Starlette(routes=[route])) as client:
        response = client.post(
            "/formal",
            json={"generation": "00000000-0000-4000-8000-000000000001"},
        )
    assert response.status_code == 409
    assert response.json() == {
        "error": {
            "code": "stale_projection_basis",
            "message": "Formal publication basis has changed",
        }
    }
    assert publish.call_count == int(pending)
    assert captured == [
        f"formal_publication_refused reason={reason} kernel_pid={os.getpid()} owner_pid={os.getppid()}"
    ]


def test_closed_log_sink_does_not_change_formal_refusal(monkeypatch):
    receive = Mock(side_effect=formal.FormalBasisRefused("pending_basis"))
    monkeypatch.setattr(
        atom_publication,
        "read_capture_upload",
        lambda _database, _generation, callback: callback(b"", object()),
    )
    monkeypatch.setattr(
        atom_publication._LOG, "warning", Mock(side_effect=OSError("closed"))
    )
    route = atom_publication._publication_route(
        "/formal", receive, object(), object(), lambda _: True
    )
    with TestClient(Starlette(routes=[route])) as client:
        response = client.post(
            "/formal",
            json={"generation": "00000000-0000-4000-8000-000000000001"},
        )
    assert response.status_code == 409
    assert response.json() == {
        "error": {
            "code": "stale_projection_basis",
            "message": "Formal publication basis has changed",
        }
    }
    receive.assert_called_once()
