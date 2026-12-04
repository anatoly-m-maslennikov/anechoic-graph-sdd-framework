"""Keep a watcher batch fenced until its Graph outcome is known."""

from threading import RLock
from unittest.mock import Mock

import pytest
from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
    kernel_client as module,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)


def client_for_batch(monkeypatch, graph_error=None):
    client = module.KernelClient.__new__(module.KernelClient)
    client._rust_batch = None
    client._watcher_atom_attempt = None
    client._current_selection = None
    client._admitted = object()
    client._query_owner = None
    events = []

    def request(operation, *args):
        events.append(operation)
        if operation in ("begin_analysis_batch", "complete_analysis_batch"):
            return {"batch": args[0]}
        return {"accepted": True}

    client.write_request = Mock(side_effect=request)
    client._publish_current_watcher_atoms = Mock(
        side_effect=lambda *_: events.append("atoms")
    )
    client.complete_startup_archive = Mock(
        side_effect=lambda: events.append("archive")
    )

    def graph(*_args, **_kwargs):
        events.append("graph")
        if graph_error:
            raise graph_error

    client._publish_watched_graph = Mock(side_effect=graph)
    monkeypatch.setattr(
        module, "partition_source_events", lambda *_: (["atom"], ["graph"])
    )
    return client, events


def test_one_batch_releases_analysis_only_after_atom_and_graph(monkeypatch):
    client, events = client_for_batch(monkeypatch)
    client._current_source_events([{"event": "one"}], False, False, None)
    assert events == [
        "begin_analysis_batch",
        "atoms",
        "archive",
        "graph",
        "source_events",
        "complete_analysis_batch",
    ]
    assert client._rust_batch is None
    begin, end = (
        client.write_request.call_args_list[0],
        client.write_request.call_args_list[-1],
    )
    assert begin.args[1] == end.args[1]


@pytest.mark.parametrize(
    "error", [ValueError("refused"), WorkbenchUnavailableError("unknown")]
)
def test_failed_graph_keeps_batch_fenced_without_redispatch(
    monkeypatch, error
):
    client, events = client_for_batch(monkeypatch, error)
    with pytest.raises(type(error)):
        client._current_source_events([{"event": "one"}], False, False, None)
    with pytest.raises(WorkbenchUnavailableError, match="unresolved"):
        client._current_source_events([{"event": "one"}], False, False, None)
    assert events == ["begin_analysis_batch", "atoms", "archive", "graph"]
    client._publish_watched_graph.assert_called_once()


def test_archive_failure_is_explicit_and_is_not_redispatched():
    client = module.KernelClient.__new__(module.KernelClient)
    client._interface_lock = RLock()
    client._archive_complete = False
    client._archive_failed = False
    client._publish_watched_atoms = Mock(side_effect=ValueError("refused"))
    with pytest.raises(WorkbenchUnavailableError, match="publication failed"):
        client.complete_startup_archive()
    with pytest.raises(WorkbenchUnavailableError, match="explicit recovery"):
        client.complete_startup_archive()
    client._publish_watched_atoms.assert_called_once()


def test_activation_receipt_only_after_success_and_outside_owner_lock(caplog):
    import logging
    from threading import Event, Thread

    client = module.KernelClient.__new__(module.KernelClient)
    client._interface_lock = RLock()
    client.typed_publication = False
    generation = Mock(source_generation="basis", generation_digest="digest")
    client._query_owner = Mock(generations=[generation])
    client._current_source_events = Mock(return_value=None)
    observed = []

    class CheckHandler(logging.Handler):
        def emit(self, record):
            unlocked = Event()

            def check():
                if client._interface_lock.acquire(blocking=False):
                    unlocked.set()
                    client._interface_lock.release()

            probe = Thread(target=check)
            probe.start()
            probe.join()
            observed.append(unlocked.is_set())

    handler = CheckHandler()
    module._ACTIVATION_LOG.addHandler(handler)
    try:
        with caplog.at_level(logging.INFO, logger=module._ACTIVATION_LOG.name):
            client.source_events([{"event": "new"}], atom_source=True)
            assert "query_generation_activated" in caplog.text
            assert observed == [True]
            caplog.clear()
            client._current_source_events.side_effect = ValueError("failed")
            with pytest.raises(ValueError, match="failed"):
                client.source_events([{"event": "next"}], atom_source=True)
            assert "query_generation_activated" not in caplog.text
    finally:
        module._ACTIVATION_LOG.removeHandler(handler)


def test_failed_query_installation_cannot_emit_activation(monkeypatch, caplog):
    import logging

    client, events = client_for_batch(monkeypatch)
    client._interface_lock = RLock()
    client.typed_publication = False
    client._query_owner = Mock(
        generations=[Mock(source_generation="old", generation_digest="old")]
    )
    client._refresh_query_generation = Mock(
        side_effect=WorkbenchUnavailableError("install failed")
    )
    with caplog.at_level(logging.INFO, logger=module._ACTIVATION_LOG.name):
        with pytest.raises(WorkbenchUnavailableError, match="install failed"):
            client.source_events([{"event": "one"}], atom_source=True)
    assert "query_generation_activated" not in caplog.text
    assert events.count("graph") == 1
    assert "complete_analysis_batch" not in events
    assert client._rust_batch is not None


def test_owner_activation_logger_exposes_info_and_respects_level(monkeypatch):
    import io
    import logging

    logger = module._ACTIVATION_LOG
    prior_handlers, prior_level, prior_propagate = (
        logger.handlers[:],
        logger.level,
        logger.propagate,
    )
    stream = io.StringIO()
    monkeypatch.setattr(module.sys, "stderr", stream)
    monkeypatch.setenv("ANECHOIC_LOG_LEVEL", "INFO")
    try:
        logger.handlers = []
        module._configure_activation_log()
        assert logger.getEffectiveLevel() == logging.INFO
        assert len(logger.handlers) == 1
        logger.info("receipt")
        assert (
            "INFO anechoic.workbench.generation receipt" in stream.getvalue()
        )
        monkeypatch.setenv("ANECHOIC_LOG_LEVEL", "WARNING")
        module._configure_activation_log()
        assert logger.getEffectiveLevel() == logging.WARNING
        assert len(logger.handlers) == 1
        before = stream.getvalue()
        logger.info("filtered")
        assert stream.getvalue() == before
    finally:
        for handler in logger.handlers:
            handler.close()
        logger.handlers = prior_handlers
        logger.setLevel(prior_level)
        logger.propagate = prior_propagate
