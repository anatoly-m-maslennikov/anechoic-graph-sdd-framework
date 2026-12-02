"""Run short-lived compiler workers for one admitted Project."""

import subprocess
from threading import Lock
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    RebuildPublication,
)

from .formal_rebuilds import (
    FormalJob,
    FormalRebuildWatcher,
    read_committed_jobs,
)


class _WorkerRun(BaseModel):
    model_config = ConfigDict(
        strict=True, extra="forbid", validate_assignment=True
    )

    id: str
    kind: Literal["model_build", "structure_refresh", "formal_inputs"]
    pid: int | None
    status: Literal["running", "failed", "completed", "timed_out", "cancelled"]
    returncode: int | None = None


class Orchestrator:
    """Track active workers and the latest terminal run of each kind."""

    def __init__(self):
        self._lock = Lock()
        self._active = {}
        self._latest = {}
        self._processes = {}
        self._cancelled = set()
        self._stopped = False
        self._formal_rebuilds = None

    def attach_formal_reader(self, reader, rebuild):
        self.start_formal_rebuilds(
            lambda: read_committed_jobs(reader), rebuild
        )

    def start_formal_rebuilds(self, read_pending, rebuild):
        """Attach the Project-bound database and worker interfaces."""
        with self._lock:
            if self._stopped or self._formal_rebuilds is not None:
                raise RuntimeError("Cannot start the formal rebuild watcher")
            watcher = FormalRebuildWatcher(read_pending, rebuild)
            watcher.start()
            self._formal_rebuilds = watcher

    def formal_job(self, project, basis):
        return FormalJob(project, "formal_inputs", "project", None, basis)

    def pending_formal_jobs(self, reader):
        return read_committed_jobs(reader)

    def rename_component(self, plan, basis, selection):
        from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.COMPONENT_LIFECYCLE_TOOLS.component_rename__pub import (
            rename_component_directory,
        )

        grant = (
            selection.root,
            selection.instance_id,
            selection.manifest_sha256,
            plan.component_id,
            plan.source,
            plan.destination,
            basis,
        )
        return rename_component_directory(
            plan, basis, grant=grant, selection=selection
        )

    def rebuild_projection(
        self,
        target,
        *,
        instance_id,
        model_pin,
        selection,
        read_basis,
        publish,
        typed=False,
    ):
        """Stage and submit the rebuild against the Project's current basis."""
        basis = read_basis(target)
        graph, capture = basis["graph"], basis["capture"]
        submission = (
            {"basis": basis["basis"]}
            if typed
            else RebuildPublication(
                instance_id=instance_id,
                model_pin=model_pin,
                atom_epoch=basis["atom_epoch"],
                graph_epoch=basis["graph_epoch"],
                target=target,
                selection=selection,
                has_graph=graph is not None,
                has_capture=capture is not None,
            )
        )
        transport = (
            {"upload_allowance": basis["upload_allowance"]}
            if typed and "upload_allowance" in basis
            else {}
        )
        return publish(submission, capture=capture, graph=graph, **transport)

    def worker_runs(self):
        """Return independent JSON-compatible snapshots of worker state."""
        with self._lock:
            return {
                "active": [
                    run.model_dump(exclude_unset=True)
                    for run in self._active.values()
                ],
                "latest": [
                    run.model_dump(exclude_unset=True)
                    for run in self._latest.values()
                ],
            }

    def stop(self):
        """Stop active children and reject future launches."""
        with self._lock:
            self._stopped = True
            for run_id, process in self._processes.items():
                if process.poll() is None:
                    process.kill()
                    self._cancelled.add(run_id)
        self.stop_formal_rebuilds()

    def stop_formal_rebuilds(self):
        with self._lock:
            watcher = self._formal_rebuilds
            self._formal_rebuilds = None
        if watcher is not None:
            watcher.stop()

    def _start(self, run, command, cwd, env, input_bytes):
        with self._lock:
            if self._stopped:
                raise RuntimeError("Orchestrator is stopped")
            try:
                process = subprocess.Popen(
                    command,
                    cwd=cwd,
                    env=env,
                    stdin=subprocess.DEVNULL
                    if input_bytes is None
                    else subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
            except OSError:
                run.status = "failed"
                self._latest[run.kind] = run
                raise
            run.pid = process.pid
            self._active[run.id] = run
            self._processes[run.id] = process
        return process

    def run_worker(
        self, kind, command, *, cwd, env, timeout, input_bytes=None
    ):
        "Run a trusted compiler command with the runtime's process settings."
        if kind not in ("model_build", "structure_refresh", "formal_inputs"):
            raise ValueError(f"Unknown worker kind: {kind}")
        run = _WorkerRun(id=uuid4().hex, kind=kind, pid=None, status="running")
        process = self._start(run, command, cwd, env, input_bytes)
        status = "failed"
        try:
            try:
                stdout, stderr = process.communicate(
                    input=input_bytes, timeout=timeout
                )
            except subprocess.TimeoutExpired as error:
                process.kill()
                error.stdout, error.stderr = process.communicate()
                status = "timed_out"
                raise
            except BaseException:
                process.kill()
                process.wait()
                raise
            status = "completed" if process.returncode == 0 else "failed"
            return subprocess.CompletedProcess(
                command, process.returncode, stdout, stderr
            )
        finally:
            with self._lock:
                if run.id in self._cancelled:
                    status = "cancelled"
                    self._cancelled.remove(run.id)
                run.status = status
                if process.returncode is not None:
                    run.returncode = process.returncode
                del self._active[run.id]
                del self._processes[run.id]
                self._latest[kind] = run
