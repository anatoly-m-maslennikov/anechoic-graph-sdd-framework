"""Keep formal publication and watcher delivery on one owner basis."""

from threading import Event, RLock, Thread
from unittest.mock import Mock

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.formal_host import (
    FormalHost,
)
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution.kernel_client import (
    KernelClient,
)


def test_formal_basis_stays_owned_until_watcher_can_publish():
    client = KernelClient.__new__(KernelClient)
    client._interface_lock = RLock()
    client.typed_publication = False
    client._query_owner = None
    entered, release, attempted, watched = (Event() for _ in range(4))
    ordering = []
    client._current_source_events = Mock(
        side_effect=lambda *_: (ordering.append("watcher"), watched.set())
    )
    host = FormalHost.__new__(FormalHost)
    host.client = client

    job = Mock(basis=("atom-1", "catalog-1"), rebuilder="formal_inputs")
    host._binding = Mock(return_value=("selection", job))

    def stage(*_):
        ordering.append("formal-start")
        entered.set()
        assert release.wait(5)
        ordering.append("formal-settled")
        return True

    host._stage_current = stage
    formal = Thread(target=host.rebuild, args=(job,))

    def deliver():
        attempted.set()
        client.source_events([], atom_source=True)

    watcher = Thread(target=deliver)
    formal.start()
    assert entered.wait(5)
    watcher.start()
    assert attempted.wait(5)
    assert not watched.wait(0.1)
    release.set()
    formal.join(5)
    watcher.join(5)
    assert not formal.is_alive() and not watcher.is_alive()
    assert ordering == ["formal-start", "formal-settled", "watcher"]
    client._current_source_events.assert_called_once()


def test_old_formal_basis_is_not_dispatched():
    client = KernelClient.__new__(KernelClient)
    client._interface_lock = RLock()
    host = FormalHost.__new__(FormalHost)
    host.client = client

    job = Mock(basis=("old", "catalog"), rebuilder="formal_inputs")
    current = Mock(basis=("new", "catalog"))
    host._binding = Mock(return_value=("selection", current))
    host._stage_current = Mock()
    assert host.rebuild(job) is False
    host._stage_current.assert_not_called()


def test_failed_formal_operation_propagates_without_resubmission():
    client = KernelClient.__new__(KernelClient)
    client._interface_lock = RLock()
    host = FormalHost.__new__(FormalHost)
    host.client = client

    job = Mock(basis=("atom", "catalog"), rebuilder="formal_inputs")
    host._binding = Mock(return_value=("selection", job))
    host._stage_current = Mock(side_effect=ValueError("explicit refusal"))
    try:
        host.rebuild(job)
    except ValueError as error:
        assert str(error) == "explicit refusal"
    else:
        raise AssertionError("formal refusal was not propagated")
    host._stage_current.assert_called_once()
