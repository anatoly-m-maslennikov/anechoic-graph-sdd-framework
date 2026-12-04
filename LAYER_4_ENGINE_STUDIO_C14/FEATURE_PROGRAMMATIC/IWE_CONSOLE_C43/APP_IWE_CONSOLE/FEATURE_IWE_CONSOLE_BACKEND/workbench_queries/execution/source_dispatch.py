"""Own the Source Loader and Graph processes for one bound Project."""

import threading
import json
import os
import time
from contextlib import closing, suppress

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.manifest_pin__pub import (
    NativeManifestChanged,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_process_client__pub import (
    capture_worker,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.capture_staging__shared import (
    append_capture,
)
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    REALIZATION_PROJECTION_MODULE,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
)

_PART_BYTES = 65536


def _capture_frames(operation, header, source):
    error = header.get("error")
    if error and error.get("type") == "NativeManifestChanged":
        raise NativeManifestChanged(error["message"])
    if header != {"result": operation}:
        raise ValueError("Unexpected capture worker response")
    line_start = True
    while part := source.readline(_PART_BYTES):
        yield part
        if line_start and part == b"null\n":
            return
        line_start = part.endswith(b"\n")
    raise ValueError("Incomplete Project capture response")


def _graph_record(source):
    while part := source.readline(_PART_BYTES):
        yield part
        if part.endswith(b"\n"):
            return
    raise ValueError("Incomplete Project Graph capture response")


class SourceProviders:
    def __init__(self, args, snapshot, *, stop_evidence=None):
        self._root = args.project_root
        self._control = args.control_root
        self._snapshot = str(snapshot)
        self._graph = JsonLineClient(
            REALIZATION_PROJECTION_MODULE,
            self._root,
            name="Realization Graph",
        )
        self._capture = None
        self._lock = threading.Lock()
        self._stopping = False
        self._stop_evidence = stop_evidence

    def rebind_structure(self, snapshot):
        self._snapshot = str(snapshot)

    def stage_graph(self, request, writer, generation, *, start):
        return self.transfer_graph(
            request,
            lambda frames: append_capture(
                writer, generation, frames, start=start
            ),
        )

    def transfer_graph(self, request, transfer):
        if (
            request.get("control_root", f"{self._root}/{self._control}")
            != f"{self._root}/{self._control}"
            or request.get("structure_snapshot", self._snapshot)
            != self._snapshot
        ):
            raise ValueError("Realization Graph Project binding changed")
        if request["operation"] in {"prepare", "traces"}:
            request = {**request, "include_capture": True}

        def stage(source):
            return transfer(_graph_record(source))

        return self._graph.request(request, copy_response=stage)

    def stage_atoms(self, request, writer, generation, *, start):
        return self.transfer_atoms(
            request,
            lambda frames: append_capture(
                writer, generation, frames, start=start
            ),
        )

    def transfer_atoms(self, request, transfer):
        binding = request["binding"]
        if (
            binding["root"] != self._root
            or binding["control_root"] != self._control
        ):
            raise ValueError("Source capture Project binding changed")
        operation = request["operation"]

        def stage(header, source):
            return transfer(_capture_frames(operation, header, source))

        worker = capture_worker(operation)
        failure = None
        try:
            with closing(worker):
                with self._lock:
                    if self._stopping or self._capture is not None:
                        raise RuntimeError(
                            "Project source service unavailable"
                        )
                    self._capture = worker
                try:
                    return worker.request(request, read_stream=stage)
                except BaseException as error:
                    caught_ns = time.monotonic_ns()
                    cause = error.__cause__
                    number = getattr(cause, "errno", None)
                    failure = {
                        "type": type(error).__name__,
                        "cause_type": type(cause).__name__ if cause else None,
                        "cause_errno": number if type(number) is int else None,
                        "caught_ns": caught_ns,
                        "transport_observed_ns": getattr(
                            error, "observed_ns", None
                        ),
                    }
                    if self._stop_evidence is not None:
                        with suppress(Exception):
                            failure["selected_stop"] = self._stop_evidence()
                    raise
                finally:
                    with self._lock:
                        self._capture = None
        finally:
            settled = worker.settlement
            if settled is not None and settled[1] != 0:
                with self._lock:
                    stopping = self._stopping
                with suppress(Exception):
                    os.write(
                        2,
                        (
                            "C45_CAPTURE_SETTLED "
                            + json.dumps(
                                {
                                    "owner_pid": os.getpid(),
                                    "child_pid": settled[0],
                                    "status": settled[1],
                                    "operation": operation,
                                    "stopping": stopping,
                                    "failure": failure,
                                }
                            )
                            + "\n"
                        ).encode(),
                    )

    def close(self):
        with self._lock:
            self._stopping = True
            capture = self._capture
        self._graph.close()
        if capture is not None:
            capture.close()
