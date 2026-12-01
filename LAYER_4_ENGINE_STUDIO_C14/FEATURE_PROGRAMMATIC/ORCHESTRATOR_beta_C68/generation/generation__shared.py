"""Package entry."""

from .generation_admission import (  # noqa: F401
    DeltaRequiresReconciliation,
    GenerationBaseChanged,
    WorkerIngestionFailure,
)

import threading
from pathlib import Path

from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.abort import AbortJobs
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.archive_operations.archive_jobs import (
    ArchiveJobs,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.generation import (
    read_reuse,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.generation_flow import (
    GenerationFlow,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.generation_live_capture import (
    GenerationLiveCapture,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.generation_requests import (
    GenerationRequests,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.startup_graph import (
    StartupGraphJobs,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.worker.generation_worker import (
    GenerationWorker,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.jobs import (
    FIELDS,
    Jobs,
    QueuedJobs,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.lifecycle.lifecycle import (
    LifecycleJobs,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout


class GenerationJobs(
    GenerationRequests,
    GenerationLiveCapture,
    GenerationFlow,
    ArchiveJobs,
    StartupGraphJobs,
    GenerationWorker,
    AbortJobs,
    LifecycleJobs,
    QueuedJobs,
    Jobs,
):
    def __init__(
        self,
        instance_id,
        binding,
        database_socket,
        watch_code=False,
        worker_socket=None,
        worker_load_seconds=None,
        *,
        skip_archives=False,
    ):
        super().__init__(instance_id)
        if not isinstance(binding, dict) or set(binding) != FIELDS - {
            "instance_id"
        }:
            raise ValueError("Invalid binding fields")
        if not all(
            isinstance(value, str) and value for value in binding.values()
        ):
            raise ValueError("Invalid binding values")
        self.binding = binding
        self.database_socket = database_socket
        self.worker_socket = worker_socket
        self.worker_load_seconds = worker_load_seconds
        self.skip_archives = skip_archives
        self.worker_mode = None
        self.stopping = threading.Event()
        self.process = self.warm_capture = self.aborted_run = None
        from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.watching.watcher import (
            SourceWatcher,
        )

        root = Path(binding["root"])
        self.watcher = SourceWatcher(
            root,
            root / binding["control_root"],
            watch_code=watch_code,
            defer_archives=True,
        )
        self.thread = None
        self.pending = self.inflight = self.generation_reuse = None
        self.flow = self.flow_context = None
        self.startup_capture = False
        self._initialize_archive()
        self._initialize_startup_graph()

    def start(self):
        self.watcher.start()
        self.startup_capture = self.startup_replay = self.graph_queued = True
        self.thread = threading.Thread(target=self._watch, daemon=True)
        self.thread.start()

    def close(self):
        self.stopping.set()
        with self.lock:
            for job in (self.pending, self.inflight, self.lifecycle_job):
                if job is not None:
                    job.event.set()
        self.watcher.close()
        self._close_archive()
        self._close_startup_graph()
        with self.lock:
            try:
                self._stop_worker()
            except OSError:
                pass
        if self.thread is not None and self.thread.is_alive():
            self.thread.join(runtime_timeout("shutdown"))

    def _watch(self):
        self.generation_reuse = read_reuse(
            self.database_socket, self.instance_id, scope="foreground"
        )
        self._watch_queue()
