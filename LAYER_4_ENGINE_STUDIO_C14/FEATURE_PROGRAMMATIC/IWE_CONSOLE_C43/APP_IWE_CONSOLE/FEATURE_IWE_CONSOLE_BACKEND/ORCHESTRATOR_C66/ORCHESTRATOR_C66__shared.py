"""Run short-lived compiler workers for one admitted Project."""

import subprocess
from threading import Event, Lock
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict

from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    RebuildPublication,
)

from .compiler_job import CompilerJob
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
    status: Literal["running", "failed", "completed", "cancelled"]
    returncode: int | None = None


class Orchestrator:
    """Track active workers and the latest terminal run of each kind."""

    def __init__(self, *, stopped=None):
        self._lock = Lock()
        self._active = {}
        self._latest = {}
        self._jobs = {}
        self._stopped = Event() if stopped is None else stopped
        self._formal_rebuilds = None
        self._formal_failed = Event()

    def attach_formal_reader(self, reader, rebuild):
        self.start_formal_rebuilds(
            lambda: read_committed_jobs(reader), rebuild
        )

    def start_formal_rebuilds(self, read_pending, rebuild):
        """Attach the Project-bound database and worker interfaces."""
        with self._lock:
            if self._stopped.is_set() or self._formal_rebuilds is not None:
                raise RuntimeError("Cannot start the formal rebuild watcher")
            watcher = FormalRebuildWatcher(
                read_pending,
                rebuild,
                stopped=self._stopped,
                on_failure=self._formal_failed.set,
            )
            watcher.start()
            self._formal_rebuilds = watcher

    @property
    def formal_rebuilds_ready(self):
        return not self._formal_failed.is_set()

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

    def request_stop(self):
        """Fence admission and signal owned compiler jobs without joining them."""
        self._stopped.set()
        with self._lock:
            jobs = tuple(self._jobs.values())
        errors = []
        stopping = []
        for job in jobs:
            try:
                job.request_stop()
                stopping.append(job)
            except (OSError, RuntimeError) as error:
                errors.append(error)
        if errors:
            raise RuntimeError(
                "Compiler job stop could not be established"
            ) from errors[0]
        return stopping

    def stop(self):
        """Fence new workers and wait for owned compiler jobs to settle."""
        stopping = self.request_stop()
        self.stop_formal_rebuilds()
        for job in stopping:
            job.finished.wait()
            if job.settlement_error is not None:
                raise RuntimeError(
                    "Compiler job settlement was unconfirmed"
                ) from job.settlement_error

    def stop_formal_rebuilds(self):
        with self._lock:
            watcher = self._formal_rebuilds
            self._formal_rebuilds = None
        if watcher is not None:
            watcher.stop()

    def _start(self, run, command, cwd, env, input_bytes):
        with self._lock:
            if self._stopped.is_set():
                raise RuntimeError("Orchestrator is stopped")
            try:
                job = CompilerJob(command, cwd, env, input_bytes)
            except OSError, ValueError:
                run.status = "failed"
                self._latest[run.kind] = run
                raise
            run.pid = job.process.pid
            self._active[run.id] = run
            self._jobs[run.id] = job
        return job

    def run_worker(self, kind, command, *, cwd, env, input_bytes=None):
        """Run a trusted compiler command with the runtime's process settings."""
        if kind not in ("model_build", "structure_refresh", "formal_inputs"):
            raise ValueError(f"Unknown worker kind: {kind}")
        run = _WorkerRun(id=uuid4().hex, kind=kind, pid=None, status="running")
        job = self._start(run, command, cwd, env, input_bytes)
        try:
            return self._run_job(run, job, command, input_bytes)
        finally:
            job.finished.set()

    def _run_job(self, run, job, command, input_bytes):
        try:
            job.admit(self._stopped)
            stdout, stderr = job.process.communicate(input=input_bytes)
            cancelled = job.settle()
        except BaseException as error:
            try:
                cancelled = job.settle(interrupted=True)
            except BaseException as settlement:
                job.settlement_error = settlement
                error.add_note(
                    f"Compiler job settlement unconfirmed: {settlement}"
                )
                raise error from settlement
            self._record_job(run, job, cancelled, interrupted=True)
            raise
        self._record_job(run, job, cancelled)
        return subprocess.CompletedProcess(
            command, job.process.returncode, stdout, stderr
        )

    def _record_job(self, run, job, cancelled, *, interrupted=False):
        status = (
            "failed" if interrupted or job.process.returncode else "completed"
        )
        with self._lock:
            run.status = "cancelled" if cancelled else status
            if job.process.returncode is not None:
                run.returncode = job.process.returncode
            del self._active[run.id]
            del self._jobs[run.id]
            self._latest[run.kind] = run
