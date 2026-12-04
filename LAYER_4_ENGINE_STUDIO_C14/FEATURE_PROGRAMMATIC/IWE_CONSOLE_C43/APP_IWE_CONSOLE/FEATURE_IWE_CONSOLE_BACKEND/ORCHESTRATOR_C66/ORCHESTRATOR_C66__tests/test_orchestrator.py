"""Exercise worker state with real child processes."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from importlib import import_module
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Event
from time import sleep
import unittest
from unittest.mock import Mock, patch


Orchestrator = import_module(
    "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
    "FEATURE_IWE_CONSOLE_BACKEND.ORCHESTRATOR_C66.ORCHESTRATOR_C66__shared"
).Orchestrator


def _run(owner, code, *, kind="model_build", cwd=None, env=None):
    return owner.run_worker(
        kind, [sys.executable, "-B", "-c", code], cwd=cwd, env=env
    )


@contextmanager
def _active_worker(owner, code, **kwargs):
    registered = Event()
    start = owner._start

    def register(*args):
        job = start(*args)
        registered.set()
        return job

    with (
        patch.object(owner, "_start", side_effect=register),
        ThreadPoolExecutor(1) as pool,
    ):
        result = pool.submit(_run, owner, code, **kwargs)
        result.add_done_callback(lambda _: registered.set())
        try:
            registered.wait()
            if result.done():
                result.result()
                raise AssertionError("Worker exited before release")
            yield result
        finally:
            owner.stop()


class TestOrchestrator(unittest.TestCase):
    def test_running_and_completed_snapshots(self):
        with tempfile.TemporaryDirectory() as temporary:
            self._assert_live_snapshot(Path(temporary).resolve())

    def _assert_live_snapshot(self, workdir):
        owner = Orchestrator()
        code = (
            "import os,time\nfrom pathlib import Path\n"
            "print(os.getcwd())\nprint(os.environ['WORKER_TEST'])\n"
            "while not Path('release').exists(): time.sleep(0.01)"
        )
        with _active_worker(
            owner, code, cwd=workdir, env={**os.environ, "WORKER_TEST": "yes"}
        ) as result:
            snapshot = owner.worker_runs()
            assert len(snapshot["active"]) == 1
            active = snapshot["active"][0]
            assert active["pid"] > 0 and active["status"] == "running"
            active["status"] = "changed"
            json.dumps(owner.worker_runs())
            (workdir / "release").touch()
            assert result.result().stdout.decode().splitlines() == [
                str(workdir),
                "yes",
            ]
        terminal = owner.worker_runs()
        assert terminal["active"] == []
        assert terminal["latest"][0]["status"] == "completed"
        assert terminal["latest"][0]["id"] == active["id"]

    def test_nonzero_and_bounded_latest(self):
        owner = Orchestrator()
        result = _run(
            owner, "import sys; sys.stderr.write('bad'); sys.exit(3)"
        )
        assert result.returncode == 3 and result.stderr == b"bad"
        assert owner.worker_runs()["latest"][0]["status"] == "failed"
        _run(owner, "pass")
        _run(owner, "pass", kind="structure_refresh")
        latest = owner.worker_runs()["latest"]
        assert len(latest) == 2
        assert {run["kind"] for run in latest} == {
            "model_build",
            "structure_refresh",
        }
        assert all(run["status"] == "completed" for run in latest)

    def test_interruption_kills_and_reaps(self):
        owner = Orchestrator()
        start = owner._start
        children = []

        def interrupt(*args):
            job = start(*args)
            children.append(job.process)
            job.process.communicate = Mock(side_effect=KeyboardInterrupt)
            return job

        try:
            with patch.object(owner, "_start", side_effect=interrupt):
                with self.assertRaises(KeyboardInterrupt):
                    _run(owner, "import signal; signal.pause()")
            snapshot = owner.worker_runs()
            assert snapshot["active"] == []
            run = snapshot["latest"][0]
            assert run["status"] == "failed"
            with self.assertRaises(ProcessLookupError):
                os.kill(run["pid"], 0)
        finally:
            for child in children:
                if child.poll() is None:
                    child.kill()
                    child.wait()

    def test_stop_kills_active_child_and_rejects_launch(self):
        owner = Orchestrator()
        with _active_worker(owner, "import signal; signal.pause()") as result:
            active = owner.worker_runs()["active"]
            assert len(active) == 1
            owner.stop()
            owner.stop()
            assert result.result().returncode != 0
        snapshot = owner.worker_runs()
        assert snapshot["active"] == []
        assert snapshot["latest"][0]["status"] == "cancelled"
        with self.assertRaises(ProcessLookupError):
            os.kill(active[0]["pid"], 0)
        with self.assertRaises(RuntimeError):
            _run(owner, "pass")

    def test_stop_settles_its_descendant_and_preserves_other_process(self):
        code = (
            "import os,signal,subprocess,sys\nfrom pathlib import Path\n"
            "tool=subprocess.Popen([sys.executable, '-B', '-c', 'import signal; signal.pause()'])\n"
            "Path('pending').write_text(str(tool.pid))\n"
            "os.replace('pending', 'tool.pid')\ntool.wait()"
        )
        with tempfile.TemporaryDirectory() as temporary:
            self._assert_scope_stop(Path(temporary), code)

    def _assert_scope_stop(self, workdir, code):
        owner = Orchestrator()
        independent = subprocess.Popen(
            [sys.executable, "-B", "-c", "import signal; signal.pause()"]
        )
        try:
            with _active_worker(owner, code, cwd=workdir) as result:
                tool = self._await_tool(workdir / "tool.pid", result)
                run = owner.worker_runs()["active"][0]
                assert os.getpgid(tool) == os.getpgid(run["pid"])
                assert os.getpgid(tool) != os.getpgid(independent.pid)
                owner.stop()
                assert result.result().returncode != 0
                assert independent.poll() is None
                assert (
                    owner.worker_runs()["latest"][0]["status"] == "cancelled"
                )
                with self.assertRaises(ProcessLookupError):
                    os.kill(tool, 0)
        finally:
            independent.kill()
            independent.wait()

    @staticmethod
    def _await_tool(marker, result):
        while not marker.exists():
            if result.done():
                result.result()
                raise AssertionError(
                    "The compiler exited before its tool started"
                )
            sleep(0.02)
        return int(marker.read_text())


if __name__ == "__main__":
    unittest.main()


class FormalPollStopTests(unittest.TestCase):
    def test_failed_formal_rebuild_is_not_resubmitted(self):
        owner = Orchestrator()
        attempts = []
        job = Mock(rebuilder="model_build")

        def rebuild(item):
            attempts.append(item)
            raise ValueError("Graph inputs changed")

        with self.assertLogs(level="ERROR") as logs:
            owner.start_formal_rebuilds(lambda: [job], rebuild)
            owner._formal_rebuilds._thread.join()
            owner.stop_formal_rebuilds()
        self.assertEqual(attempts, [job])
        self.assertIn("Formal rebuild failed", "\n".join(logs.output))
        self.assertFalse(owner.formal_rebuilds_ready)

    def test_owner_stop_fences_an_inflight_poll(self):
        stopped = Event()
        entered = Event()
        release = Event()
        calls = []
        owner = Orchestrator(stopped=stopped)

        def pending():
            calls.append("read")
            entered.set()
            release.wait()
            raise RuntimeError("transport lost")

        with self.assertLogs(level="WARNING") as logs:
            owner.start_formal_rebuilds(pending, Mock())
            entered.wait()
            stopped.set()
            release.set()
            owner.stop_formal_rebuilds()
        self.assertEqual(calls, ["read"])
        self.assertIn("poll failed during owner stop", "\n".join(logs.output))
        self.assertTrue(owner.formal_rebuilds_ready)

    def test_live_poll_failure_is_explicit_and_not_repeated(self):
        owner = Orchestrator()
        calls = []

        def pending():
            calls.append("read")
            raise RuntimeError("live failure")

        with self.assertLogs(level="ERROR") as logs:
            owner.start_formal_rebuilds(pending, Mock())
            owner._formal_rebuilds._thread.join()
            owner.stop_formal_rebuilds()
        self.assertEqual(calls, ["read"])
        self.assertIn("Formal rebuild poll failed", "\n".join(logs.output))
        self.assertFalse(owner.formal_rebuilds_ready)
