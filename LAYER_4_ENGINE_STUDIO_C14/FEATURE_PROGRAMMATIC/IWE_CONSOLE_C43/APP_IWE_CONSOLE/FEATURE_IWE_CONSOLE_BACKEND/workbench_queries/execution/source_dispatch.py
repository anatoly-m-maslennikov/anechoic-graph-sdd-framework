"""Own the Source Loader and Graph processes for one bound Project."""

import json
import logging
import threading
from contextlib import closing, contextmanager
from functools import partial
from socket import socketpair

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.manifest_pin__pub import (
    NativeManifestChanged,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_basis__pub import (
    capture_request,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_process_client__pub import (
    capture_worker,
)
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    REALIZATION_PROJECTION_MODULE,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
)

_LOG = logging.getLogger(__name__)
_TERMINATOR = b"null\n"


class _CaptureRefused(Exception):
    """The worker sent a complete typed refusal."""


def _copy_capture(sink, header, source):
    sink.write(json.dumps(header).encode() + b"\n")
    if "error" in header:
        raise _CaptureRefused()
    for line in source:
        if line == _TERMINATOR:
            return
        sink.write(line)
    raise OSError("Incomplete Project capture response")


def _copy_graph(sink, source):
    while data := source.readline(65536):
        sink.write(data)
        if data.endswith(b"\n"):
            return
    raise OSError("Incomplete Realization Graph response")


class SourceProviders:
    def __init__(self, args, snapshot):
        self._root = args.project_root
        self._control = args.control_root
        self._snapshot = str(snapshot)
        self._graph = JsonLineClient(
            REALIZATION_PROJECTION_MODULE, self._root, name="Realization Graph"
        )
        self._capture = None
        self._lock = threading.Lock()
        self._stopping = False

    def graph(self, request, *, copy_response=None):
        if (
            request.get("control_root", f"{self._root}/{self._control}")
            != f"{self._root}/{self._control}"
            or request.get("structure_snapshot", self._snapshot)
            != self._snapshot
        ):
            raise ValueError("Realization Graph Project binding changed")
        return self._graph.request(request, copy_response=copy_response)

    def startup_capture(self, binding, sink):
        request = capture_request(binding.selection, binding.status_domains)
        try:
            self._write_capture(request, sink)
        except _CaptureRefused as error:
            raise ValueError(
                "The admitted Project changed during startup"
            ) from error

    def startup_graph(self, binding, channel):
        self.graph(
            {
                "operation": "prepare",
                "control_root": str(binding.selection.control_root),
                "structure_snapshot": self._snapshot,
                "options": binding.realization_options,
                "previous": json.loads(channel.readline()),
                "changes": None,
                "force_parse": False,
                "rebuild": False,
                "include_measurements": True,
            },
            copy_response=partial(_copy_graph, channel),
        )
        channel.flush()

    def _write_capture(self, request, sink):
        binding = request["binding"]
        if (
            binding["root"] != self._root
            or binding["control_root"] != self._control
        ):
            raise ValueError("Source capture Project binding changed")
        with closing(capture_worker(request["operation"])) as worker:
            with self._lock:
                if self._stopping:
                    raise RuntimeError("Project source service closed")
                self._capture = worker
            try:
                worker.request(
                    request, read_stream=partial(_copy_capture, sink)
                )
                # The single-shot Worker already terminated successfully.
                sink.write(_TERMINATOR)
            finally:
                with self._lock:
                    self._capture = None

    def _capture_to_channel(self, request, channel):
        with channel, channel.makefile("wb", buffering=65536) as sink:
            try:
                self._write_capture(request, sink)
            except _CaptureRefused:
                pass
            except OSError, RuntimeError, ValueError, TypeError, KeyError:
                _LOG.exception("Project source capture failed")
            try:
                sink.flush()
            except BrokenPipeError:
                pass

    @contextmanager
    def atom_frames(self, request):
        # Forward frames with backpressure until the Worker confirms completion.
        reader, writer = socketpair()
        worker = threading.Thread(
            target=self._capture_to_channel,
            args=(request, writer),
            daemon=True,
        )
        worker.start()
        try:
            with reader.makefile("rb") as stream:
                line = stream.readline()
                if not line:
                    raise ValueError("Capture worker produced no Atom facts")
                header = json.loads(line)
                error = header.get("error")
                if error and error.get("type") == "NativeManifestChanged":
                    raise NativeManifestChanged(error["message"])
                if header != {"result": request["operation"]}:
                    raise ValueError("Unexpected capture worker response")
                yield iter(partial(stream.read1, 65536), b"")
        finally:
            reader.close()
            worker.join()

    def close(self):
        with self._lock:
            self._stopping = True
            capture = self._capture
        self._graph.close()
        if capture is not None:
            capture.close()
