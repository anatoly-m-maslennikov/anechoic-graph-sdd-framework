"""Retain a visible analysis failure with its actual process identity."""

import os
from threading import Event, Lock, RLock, Thread
from pathlib import Path
from unittest.mock import Mock

import pytest
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.kernel_runtime__shared import (
    native_query_projection as module,
)


@pytest.mark.parametrize("stale", [True, False])
def test_analysis_error_records_owner_and_does_not_resubmit(capsys, stale):
    owner = object.__new__(module.NativeQueryProjection)
    owner._analysis_lock = Lock()
    owner._interface_lock = RLock()
    owner._analysis_dirty = True
    owner._analysis_thread = object()
    owner._analysis_batch = None
    owner._watch_stop = Event()
    owner._store = object()
    owner._read_deferred_analysis = Mock(return_value=({}, "basis"))
    error = (
        module.realization_projection.StaleAnalysisBasis(
            "Analysis Graph basis changed"
        )
        if stale
        else RuntimeError("unexpected analysis failure")
    )
    owner._execute_deferred_analysis = Mock(side_effect=error)
    owner._run_deferred_analysis()
    owner._execute_deferred_analysis.assert_called_once()
    assert owner._analysis_thread is None
    assert capsys.readouterr().err.strip() == (
        f"Deferred Realization analysis failed: {error}; "
        f"kernel_pid={os.getpid()} owner_pid={os.getppid()}"
    )


@pytest.mark.parametrize(
    ("local_watcher", "deferred", "immediate"),
    [
        (False, (), False),
        (False, ("archive",), False),
        (False, None, False),
        (True, None, True),
    ],
)
def test_startup_analysis_waits_for_deferred_archive(
    local_watcher, deferred, immediate
):
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.kernel_runtime__shared import (
        native_query_startup,
    )

    capture = Mock(deferred_archives=deferred)
    owner = Mock()
    owner._root = Path("/project")
    owner._store = Mock()
    owner._inputs.realization_options = None
    owner._import_options.return_value = None
    owner._startup_projection.return_value = capture
    owner._retain_capture.side_effect = lambda value: setattr(
        owner, "_capture", value
    )
    native_query_startup.NativeQueryStartup.start(
        owner, local_watcher=local_watcher, capture=capture
    )
    assert owner._schedule_analysis.call_count == int(immediate)
    if not immediate:
        owner._capture_epoch = 0
        module.NativeQueryProjection._retain_capture(
            owner, Mock(deferred_archives=None)
        )
        owner._schedule_analysis.assert_called_once_with()


def test_batch_defers_analysis_until_graph_basis_is_settled(monkeypatch):
    class Record:
        def __init__(self, **values):
            self.__dict__.update(values)

    owner = object.__new__(module.NativeQueryProjection)
    owner._analysis_lock = Lock()
    owner._analysis_batch = None
    owner._analysis_dirty = False
    owner._analysis_thread = None
    owner._watch_stop = Event()
    owner._startup_complete = True
    basis = ["old"]
    observed = []
    finished = Event()
    store = Record(
        _lock=RLock(),
        _result_sessions=Record(publish=lambda fn: fn()),
        _connection=object(),
    )
    owner._store = store
    owner._read_deferred_analysis = Mock(side_effect=lambda _: ({}, basis[0]))
    owner._execute_deferred_analysis = Mock(
        return_value={"measurements": [], "state": {}}
    )
    owner._stage_graph_results = Mock(return_value={})
    owner._finish_graph_results = Mock()

    def publish(_connection, current, _measurements, _state):
        observed.append(current)
        finished.set()

    monkeypatch.setattr(
        module.realization_projection, "publish_analysis", publish
    )
    token = "a" * 32
    assert owner.begin_analysis_batch(token) == {"batch": token}
    basis[0] = "atom_only"
    owner._schedule_analysis()
    basis[0] = "atom_and_graph"
    owner._schedule_analysis()
    owner._read_deferred_analysis.assert_not_called()
    assert owner.complete_analysis_batch(token) == {"batch": token}
    finished.wait()
    with owner._analysis_lock:
        worker = owner._analysis_thread
    if worker is not None:
        worker.join()
    assert observed == ["atom_and_graph"]
    owner._execute_deferred_analysis.assert_called_once()


@pytest.mark.parametrize("token", [None, "", "not-a-token", "b" * 32])
def test_idle_batch_completion_refuses_and_does_not_start_analysis(token):
    owner = object.__new__(module.NativeQueryProjection)
    owner._analysis_lock = Lock()
    owner._analysis_batch = None
    owner._analysis_dirty = True
    owner._analysis_thread = None
    owner._watch_stop = Event()
    with pytest.raises((ValueError, module.WorkbenchUnavailableError)):
        owner.complete_analysis_batch(token)
    assert owner._analysis_dirty
    assert owner._analysis_thread is None


def test_wrong_batch_completion_keeps_dirty_analysis_fenced():
    owner = object.__new__(module.NativeQueryProjection)
    owner._analysis_lock = Lock()
    owner._analysis_batch = "a" * 32
    owner._analysis_dirty = True
    owner._analysis_thread = None
    owner._watch_stop = Event()
    with pytest.raises(module.WorkbenchUnavailableError):
        owner.complete_analysis_batch("b" * 32)
    assert owner._analysis_batch == "a" * 32
    assert owner._analysis_dirty
    assert owner._analysis_thread is None


def test_http_dispatch_releases_interface_lock_before_join():
    from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59 import kernel_process

    owner = object.__new__(module.NativeQueryProjection)
    owner._analysis_lock = Lock()
    owner._interface_lock = RLock()
    owner._analysis_batch = None
    owner._watch_stop = Event()
    release, joining = Event(), Event()
    acquired, outcome = [], []

    def old_worker():
        release.wait()
        got = owner._interface_lock.acquire(blocking=False)
        acquired.append(got)
        if got:
            owner._interface_lock.release()
        with owner._analysis_lock:
            owner._analysis_thread = None

    worker = Thread(target=old_worker)
    worker.start()

    class JoinWitness:
        def join(self):
            joining.set()
            worker.join()

    owner._analysis_thread = JoinWitness()
    method = owner.begin_analysis_batch
    methods = {
        "status": object(),
        "run": object(),
        "begin_analysis_batch": method,
    }

    def dispatch():
        outcome.append(
            kernel_process._call_operation(
                owner, methods, method, ["a" * 32], {}
            )
        )

    request = Thread(target=dispatch)
    request.start()
    try:
        assert joining.wait(5), "begin did not reach the owned worker join"
    finally:
        release.set()
        request.join()
        worker.join()
    assert acquired == [True]
    assert outcome == [{"batch": "a" * 32}]
