"""Build and admit the startup Realization Graph after core readiness."""

import json
import os
import signal
import shutil
import tempfile
import threading
from contextlib import closing
from pathlib import Path
from urllib.parse import urlencode

from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.generation import (
    admit_generation,
    worker_request,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.worker.checkpoint.startup_checkpoint import (
    ReuseRecord,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.worker.generation_worker import (
    GENERATION_ERRORS,
    ForegroundCoverageLost,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.worker.worker_reply import (
    parse_graph_result,
)
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.jobs import UnixConnection
from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.watching.poll_coverage.watcher_diagnostics import (
    FOREGROUND_FENCE_MESSAGE,
    emit_record,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout


class StartupGraphJobs:
    def _attempt_explicit_graph(self, reuse):
        if reuse is None or reuse.get("graph_config") is None:
            raise ValueError(
                "Realization Graph requires an admitted core generation"
            )
        epoch = self.watcher.capture_epoch()
        if epoch is None:
            raise ForegroundCoverageLost(FOREGROUND_FENCE_MESSAGE)
        request = worker_request(
            self.binding, self.database_socket, self.instance_id, reuse, None
        )
        if "structure" not in request:
            raise ValueError(
                "Realization Graph requires an admitted Structure"
            )
        request.update(graph_only=True, force_graph=True, watcher_guarded=True)
        with tempfile.TemporaryDirectory(
            prefix="anechoic-graph-"
        ) as directory:
            payload = parse_graph_result(
                self._communicate_worker(directory, request),
                reuse["base_generation"],
            )
            self._check_explicit_graph_fence(epoch)
            admitted = admit_generation(
                self.database_socket,
                self.instance_id,
                directory if "batch_artifact" in payload else None,
                payload,
                None,
                force_graph=True,
            )
        self.live_generation = admitted["generation"]
        self.generation_reuse = ReuseRecord.model_validate(
            {
                **reuse,
                **payload["reuse"],
                "base_generation": self.live_generation,
            }
        )
        self.analysis_queued = True
        self.watcher.queue.put({})
        return {"state": "succeeded", **admitted, "result_ids": {}}

    def _check_explicit_graph_fence(self, epoch):
        if (
            self.watcher.capture_fence(
                epoch,
                timeout=runtime_timeout("request"),
                run_id=self.active.run_id if self.active else None,
            )
            is not True
        ):
            raise ForegroundCoverageLost(FOREGROUND_FENCE_MESSAGE)

    def _initialize_startup_graph(self):
        self.graph_queued = False
        self.graph_thread = None
        self.graph_process = None
        self.graph_result = None
        self.graph_temp = None
        self.analysis_queued = False
        self.analysis_thread = None
        self.analysis_process = None

    def _run_startup_graph(self):
        if (
            self.startup_capture
            or self.startup_replay
            or self.stopping.is_set()
        ):
            return
        if self.graph_thread is not None:
            if self.graph_thread.is_alive():
                return
            self.graph_thread = None
            self._finish_startup_graph()
        self._run_graph_analysis()
        if not self.graph_queued:
            return
        if (
            self.archive_reconciliation_pending
            or self.archive_thread is not None
            and self.archive_run is not None
            or self.deferred_archive is not None
            and (self.archive_run is None or self.archive_dirty)
        ):
            return
        witness = self.generation_reuse
        if witness is None or witness.graph_config is None:
            self.graph_queued = False
            return
        epoch = self.watcher.capture_epoch()
        if epoch is None:
            return
        self.graph_queued = False
        reuse = witness.model_dump(exclude_unset=True)
        self.graph_thread = threading.Thread(
            target=self._capture_startup_graph,
            args=(reuse, epoch, self.watcher.foreground_events()),
            daemon=True,
        )
        self.graph_thread.start()

    def _capture_startup_graph(self, reuse, epoch, events):
        base = reuse["base_generation"]
        try:
            request = worker_request(
                self.binding,
                self.database_socket,
                self.instance_id,
                reuse,
                None,
            )
            if "structure" not in request:
                raise ValueError("The startup graph has no admitted Structure")
            request.update(graph_only=True, watcher_guarded=True)
            directory = tempfile.mkdtemp(prefix="anechoic-graph-")
            self.graph_temp = directory
            payload = parse_graph_result(
                self._communicate_worker(directory, request, graph=True),
                base,
            )
            if (
                self.watcher.replay_fence(
                    epoch, timeout=runtime_timeout("request")
                )
                is not True
            ):
                raise ValueError("The startup graph lost watcher coverage")
        except GENERATION_ERRORS as error:
            payload = error
        self.graph_result = (base, events, payload)
        self.watcher.queue.put({})

    def _finish_startup_graph(self):
        try:
            self._admit_startup_graph()
        finally:
            if self.graph_temp is not None:
                shutil.rmtree(self.graph_temp, ignore_errors=True)
                self.graph_temp = None

    def _admit_startup_graph(self):
        (base, events, payload), self.graph_result = self.graph_result, None
        witness = self.generation_reuse
        if (
            witness is None
            or base != witness.base_generation
            or events != self.watcher.foreground_events()
        ):
            self.graph_queued = True
            return
        try:
            if isinstance(payload, Exception):
                raise payload
            if payload.get("unchanged") is True:
                self.analysis_queued = True
                return
            admitted = admit_generation(
                self.database_socket,
                self.instance_id,
                self.graph_temp if "batch_artifact" in payload else None,
                payload,
                None,
            )
            self.live_generation = admitted["generation"]
            self.generation_reuse = witness.model_copy(
                update={
                    **payload["reuse"],
                    "base_generation": self.live_generation,
                }
            )
            self.analysis_queued = True
        except GENERATION_ERRORS as error:
            emit_record(
                "ERROR",
                "realization_graph_failed",
                "graph",
                "failed",
                details={"message": str(error)[-2048:]},
            )

    def _run_graph_analysis(self):
        if self.analysis_thread is not None:
            if self.analysis_thread.is_alive():
                return
            self.analysis_thread = None
        if not self.analysis_queued or self.graph_queued:
            return
        witness = self.generation_reuse
        if witness is None or witness.graph_config is None:
            self.analysis_queued = False
            return
        epoch = self.watcher.capture_epoch()
        if epoch is None:
            return
        self.analysis_queued = False
        self.analysis_thread = threading.Thread(
            target=self._capture_graph_analysis,
            args=(witness.model_dump(exclude_unset=True), epoch),
            daemon=True,
        )
        self.analysis_thread.start()

    def _validate_analysis_payload(self, payload, directory_guard):
        if not isinstance(payload, dict) or set(payload) not in (
            {"code", "specs", "bindings", "state"},
            {"batch_artifact"},
        ):
            raise ValueError("Invalid Graph analysis Worker result")
        if "batch_artifact" in payload:
            artifact = payload["batch_artifact"]
            if not isinstance(artifact, dict) or set(artifact) != {
                "sha256",
                "bytes",
            }:
                raise ValueError("Invalid Graph analysis artifact")
            payload["batch_artifact"] = artifact | {
                "path": str(
                    Path(directory_guard.name).resolve()
                    / "generation-batches.jsonl"
                )
            }

    def _run_analysis_worker(self, request):
        for attempt in range(2):
            directory_guard = tempfile.TemporaryDirectory(
                prefix="anechoic-analysis-"
            )
            try:
                payload = json.loads(
                    self._communicate_worker(
                        directory_guard.name, request, analysis=True
                    )
                )
                return directory_guard, payload
            except GENERATION_ERRORS:
                directory_guard.cleanup()
                directory_guard = None
                if attempt or self.stopping.wait(1):
                    raise

    def _capture_graph_analysis(self, reuse, epoch):
        directory_guard = None
        try:
            with closing(UnixConnection(self.database_socket)) as connection:
                connection.request(
                    "GET",
                    "/generation/analysis?"
                    + urlencode({"instance_id": self.instance_id}),
                )
                response = connection.getresponse()
                if response.status != 200:
                    raise ValueError("Graph analysis basis is unavailable")
                status = json.loads(response.read())["result"]
            if status["current"]:
                return
            basis = status["basis"]
            if basis[0] != reuse["base_generation"]:
                raise ValueError("Graph analysis generation changed")
            if status.get("inputs") is None:
                raise ValueError("Committed analysis inputs are unavailable")
            request = worker_request(
                self.binding,
                self.database_socket,
                self.instance_id,
                reuse,
                None,
            )
            if "structure" not in request:
                raise ValueError("Graph analysis Structure is unavailable")
            request.update(
                analysis_only=True,
                watcher_guarded=True,
                analysis_inputs=status["inputs"],
            )
            directory_guard, payload = self._run_analysis_worker(request)
            self._validate_analysis_payload(payload, directory_guard)
            if (
                self.watcher.replay_fence(
                    epoch, timeout=runtime_timeout("request")
                )
                is not True
            ):
                raise ValueError("Graph analysis lost watcher coverage")
            with closing(UnixConnection(self.database_socket)) as connection:
                connection.request(
                    "PUT",
                    "/generation/analysis",
                    json.dumps(
                        {
                            "instance_id": self.instance_id,
                            "basis": basis,
                            **payload,
                        }
                    ).encode(),
                    {"Content-Type": "application/json"},
                )
                response = connection.getresponse()
                if response.status != 200:
                    raise ValueError("Graph analysis publication rejected")
                response.read()
        except GENERATION_ERRORS as error:
            emit_record(
                "ERROR",
                "graph_analysis_failed",
                "analysis",
                "failed",
                details={"message": str(error)[-2048:]},
            )
        finally:
            if directory_guard is not None:
                directory_guard.cleanup()
            self.watcher.queue.put({})

    def _close_startup_graph(self):
        with self.lock:
            for process in (self.graph_process, self.analysis_process):
                if process is not None and process.poll() is None:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
        if self.graph_thread is not None:
            self.graph_thread.join(runtime_timeout("shutdown"))
        if self.analysis_thread is not None:
            self.analysis_thread.join(runtime_timeout("shutdown"))
        if self.graph_temp is not None:
            shutil.rmtree(self.graph_temp, ignore_errors=True)
            self.graph_temp = None
