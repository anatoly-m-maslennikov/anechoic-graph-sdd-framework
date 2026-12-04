"""Preserve the owning generation across activation and uncertain replies."""

from threading import Event, Thread
from unittest.mock import Mock

import pytest

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
    _generation_router as module,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)


def Generation(name, scope="bound"):
    generation = Mock(scope=scope, socket=name, instance="project")
    generation.name = name
    generation.process.poll.return_value = None
    generation.credential = object()
    return generation


def test_old_run_and_page_remain_pinned_during_activation(monkeypatch):
    entered, release = Event(), Event()
    calls = []
    first, second = Generation("old"), Generation("new")

    def operation(owner, credential, name, args, kwargs):
        calls.append((owner.name, name))
        if owner is first and name == "run":
            entered.set()
            release.wait()
        return (
            {"query_id": owner.name}
            if name == "run"
            else {"rows": [[owner.name]]}
        )

    monkeypatch.setattr(module, "query_generation_operation", operation)
    reader = Mock()
    reader.operation.return_value = {"changed": True}
    monkeypatch.setattr(module, "open_read", Mock(return_value=reader))
    router = module.GenerationRouter("bound")
    router.activate(first)
    outcome = []
    worker = Thread(
        target=lambda: outcome.append(
            router.operation("run", ["SELECT 1"], {})
        )
    )
    worker.start()
    try:
        entered.wait()
        router.activate(second)
        assert router.retired() == ()
    finally:
        release.set()
        worker.join()
    assert outcome == [{"query_id": "old"}]
    assert router.operation("page", ["old", 0], {}) == {"rows": [["old"]]}
    assert router.operation("run", ["SELECT 2"], {}) == {"query_id": "new"}
    assert calls == [("old", "run"), ("old", "page"), ("new", "run")]
    assert router.retired() == ()
    router.release_result("old")
    assert router.retired() == (first,)


def test_unknown_reply_keeps_generation_and_scope_mismatch_refuses(
    monkeypatch,
):
    old, new = Generation("old"), Generation("new")
    router = module.GenerationRouter("bound")
    with pytest.raises(WorkbenchUnavailableError):
        router.activate(Generation("foreign", scope="other"))
    router.activate(old)
    with pytest.raises(ValueError, match="Save"):
        router.operation("run", ["SELECT 1"], {"save": True})
    invoke = Mock(side_effect=WorkbenchUnavailableError("unknown"))
    monkeypatch.setattr(module, "query_generation_operation", invoke)
    with pytest.raises(WorkbenchUnavailableError, match="unknown"):
        router.operation("run", ["SELECT 1"], {})
    with pytest.raises(WorkbenchUnavailableError, match="unknown"):
        router.operation("run", ["SELECT 2"], {})
    assert invoke.call_count == 1
    router.activate(new)
    assert router.retired() == ()
    assert invoke.call_count == 1


def test_query_owner_refresh_pins_old_result_and_closes_failed_successor(
    monkeypatch,
):
    from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
        _query_generation_launch as launch,
    )

    old, new, failed = (Generation(name) for name in ("old", "new", "failed"))
    for item in (old, new, failed):
        item.ready = Mock()
        item.close = Mock()
    failed.ready.side_effect = RuntimeError("refused")
    candidates = iter((old, new, failed))
    monkeypatch.setattr(launch, "QueryGeneration", lambda *_: next(candidates))
    monkeypatch.setattr(
        module,
        "query_generation_operation",
        lambda owner, credential, name, args, kwargs: (
            {"query_id": owner.name}
            if name == "run"
            else {"rows": [[owner.name]]}
        ),
    )
    producer = Mock()
    owner = launch.QueryOwner(producer, object())
    owner.refresh()
    assert owner.router.operation("run", ["SELECT 1"], {}) == {
        "query_id": "old"
    }
    owner.refresh()
    assert owner.router.operation("page", ["old", 0], {}) == {
        "rows": [["old"]]
    }
    assert owner.router.operation("run", ["SELECT 2"], {}) == {
        "query_id": "new"
    }
    with pytest.raises(RuntimeError, match="refused"):
        owner.refresh()
    failed.close.assert_called_once()
    assert owner.router.operation("page", ["new", 0], {}) == {
        "rows": [["new"]]
    }
    owner.close()
    old.close.assert_called_once()
    new.close.assert_called_once()


def test_retirement_waits_for_last_result_and_successful_drop(monkeypatch):
    from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.execution import (
        _query_generation_launch as launch,
    )

    old, new = Generation("old"), Generation("new")
    for generation in (old, new):
        generation.ready, generation.close = Mock(), Mock()
    candidates = iter((old, new))
    monkeypatch.setattr(launch, "QueryGeneration", lambda *_: next(candidates))
    ids = iter(("one", "two"))
    monkeypatch.setattr(
        module,
        "query_generation_operation",
        lambda *_: {"query_id": next(ids)},
    )
    reader = Mock()
    reader.operation.return_value = {"changed": True}
    monkeypatch.setattr(module, "open_read", Mock(return_value=reader))
    owner = launch.QueryOwner(Mock(), object())
    owner.refresh()
    owner.router.operation("run", ["SELECT 1"], {})
    owner.router.operation("run", ["SELECT 2"], {})
    owner.refresh()
    owner.result_control("one", "drop")
    old.close.assert_not_called()
    owner.result_control("two", "drop")
    old.close.assert_called_once()
    assert owner.generations == [new]
    owner.close()
    new.close.assert_called_once()


def test_unknown_result_control_fences_retirement(monkeypatch):
    old, new = Generation("old"), Generation("new")
    router = module.GenerationRouter("bound")
    router.activate(old)
    monkeypatch.setattr(
        module, "query_generation_operation", lambda *_: {"query_id": "one"}
    )
    router.operation("run", ["SELECT 1"], {})
    router.activate(new)
    reader = Mock()
    reader.operation.side_effect = module.KernelReadError("connection lost")
    monkeypatch.setattr(module, "open_read", Mock(return_value=reader))
    with pytest.raises(WorkbenchUnavailableError, match="unknown"):
        router.result_control("one", "drop")
    assert router.take_retired() == ()
    with pytest.raises(WorkbenchUnavailableError, match="unknown"):
        router.result_control("one", "drop")
    reader.operation.assert_called_once()


def test_lifecycle_lease_keeps_old_generation_until_call_returns():
    old, new = Generation("old"), Generation("new")
    router = module.GenerationRouter("bound")
    router.activate(old)
    with router.active_lease() as generation:
        assert generation is old
        router.activate(new)
        assert router.take_retired() == ()
    assert router.take_retired() == (old,)


def test_async_stream_cancellation_releases_generation(monkeypatch):
    import asyncio

    async def control():
        first, second = Generation("old"), Generation("new")
        entered, closed = asyncio.Event(), asyncio.Event()
        calls = []

        async def stream(owner, credential, sql, options):
            calls.append((owner.name, sql))
            try:
                yield {"type": "columns", "columns": []}
                entered.set()
                await asyncio.Event().wait()
            finally:
                closed.set()

        monkeypatch.setattr(module, "query_generation_astream", stream)
        router = module.GenerationRouter("bound")
        router.activate(first)
        source = router.astream("SELECT 1", {})
        assert (await anext(source))["type"] == "columns"
        router.activate(second)
        task = asyncio.create_task(anext(source))
        await entered.wait()
        assert router.retired() == ()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
        await source.aclose()
        assert closed.is_set()
        assert calls == [("old", "SELECT 1")]
        # A local close does not prove that the remote query handler settled.
        assert router.retired() == ()

    asyncio.run(control())
