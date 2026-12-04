"""Verify C112 dispatch stays within the admitted Runtime surface."""

import json
from pathlib import Path

import pytest
from pydantic import BaseModel

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER import _transport
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import (
    KernelReadError,
    open_read,
)
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write import open_write


_SOCKET = Path("/tmp/c112-test.sock")
_INSTANCE = "admitted-instance"


class Credential(BaseModel):
    socket_path: Path
    instance_id: str
    component: str
    operations: tuple[str, ...]
    token: str


def credential(component, *operations):
    return Credential(
        socket_path=_SOCKET,
        instance_id=_INSTANCE,
        component=component,
        operations=operations,
        token="test-bearer",
    )


@pytest.mark.parametrize(
    ("factory", "component", "operations"),
    [
        (open_read, "C45", ("startup_publication",)),
        (open_read, "C21", ("atom_basis",)),
        (open_read, "C111", ("atom_basis",)),
        (open_read, "C45", ("atom_basis", "rebuild_basis")),
        (open_write, "C45", ("atom_basis",)),
        (open_write, "C111", ("atom_publication",)),
        (open_write, "C46", ("run",)),
        (open_write, "C45", ("execute",)),
    ],
)
def test_refuses_wrong_surface(factory, component, operations):
    with pytest.raises(ValueError, match="denied"):
        factory(
            _SOCKET, _INSTANCE, credential=credential(component, *operations)
        )


@pytest.mark.parametrize(
    ("factory", "operations"),
    [(open_read, ("atom_basis",)), (open_write, ("run",))],
)
def test_refuses_rebinding(factory, operations):
    grant = credential("C45", *operations)
    with pytest.raises(ValueError, match="binding denied"):
        factory(_SOCKET.with_suffix(".foreign"), _INSTANCE, credential=grant)
    with pytest.raises(ValueError, match="binding denied"):
        factory(_SOCKET, "foreign-instance", credential=grant)


def test_scopes_route_with_the_original_caller(monkeypatch):
    requests = []

    def transport(socket_path, path, payload, headers):
        assert socket_path == _SOCKET
        assert headers["Authorization"] == "Bearer test-bearer"
        requests.append(
            (path, headers["X-Anechoic-Component"], json.loads(payload))
        )
        return 200, b'{"result":{"rows":[]}}'

    monkeypatch.setattr(_transport, "post_json", transport)
    atom = open_read(
        _SOCKET,
        _INSTANCE,
        credential=credential("C45", "atom_basis"),
    )
    catalog = open_read(
        _SOCKET, _INSTANCE, credential=credential("C111", "select")
    )
    writer = open_write(
        _SOCKET, _INSTANCE, credential=credential("C45", "run")
    )
    assert not hasattr(atom, "rebuild_basis")
    assert not hasattr(catalog, "select")
    assert not hasattr(writer, "execute")
    assert not hasattr(writer, "upload")
    assert atom.atom_basis({}) == {"rows": []}
    assert catalog.lifecycle_catalog() == []
    assert writer.operation("run", ["SELECT 1"], {}) == {"rows": []}
    assert [(path, caller) for path, caller, _ in requests] == [
        ("/database/atom-basis", "C45"),
        ("/database/lifecycle-catalog", "C111"),
        ("/database", "C45"),
    ]
    assert all(
        payload["instance_id"] == _INSTANCE for _, _, payload in requests
    )


def test_propagates_the_precommit_basis_code(monkeypatch):
    monkeypatch.setattr(
        _transport,
        "post_json",
        lambda *_: (503, b'{"error":{"code":"workbench_unavailable"}}'),
    )
    atom = open_read(
        _SOCKET, _INSTANCE, credential=credential("C45", "atom_basis")
    )
    with pytest.raises(KernelReadError) as fault:
        atom.atom_basis({})
    assert fault.value.code == "workbench_unavailable"


def test_query_read_only_dispatch_and_local_refusals(monkeypatch):
    calls = []

    def transport(path, route, body, headers):
        calls.append((path, route, json.loads(body), headers))
        return 200, b'{"result":{"rows":[["ok"]]}}'

    monkeypatch.setattr(_transport, "post_json", transport)
    handle = open_read(
        _SOCKET,
        _INSTANCE,
        credential=credential("C45", "check", "run", "page"),
    )
    assert handle.operation("run", ["SELECT 1"], {}) == {"rows": [["ok"]]}
    assert calls[0][1] == "/database"
    assert calls[0][2]["instance_id"] == _INSTANCE
    for name, kwargs in (
        ("run", {"save": True}),
        ("run", {"name": "x"}),
        ("schema", {}),
    ):
        with pytest.raises(ValueError):
            handle.operation(name, ["SELECT 1"], kwargs)
    assert len(calls) == 1
    with pytest.raises(ValueError, match="denied"):
        open_read(_SOCKET, _INSTANCE, credential=credential("C111", "run"))
