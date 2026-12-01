"""Own Source Loader and Graph Workers for one bound Project."""

from contextlib import closing, contextmanager
from functools import partial
import json
import logging
from socketserver import StreamRequestHandler, UnixStreamServer
import threading

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.capture.capture_process_client__pub import (
    capture_request,
    capture_worker,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.manifest_pin__pub import (
    NativeManifestChanged,
)
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    REALIZATION_PROJECTION_MODULE,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
)

_LOG = logging.getLogger(__name__)
_TERMINATOR = b"null\n"
_CAPTURE = {"capture", "capture_delta"}
_GRAPH = {"prepare", "traces", "measure"}


class _CaptureRefused(Exception):
    """The worker sent a complete typed refusal."""


@contextmanager
def atom_frames(source, request):
    with source.stream(request) as stream:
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


def _copy_graph(sink, source):
    while data := source.readline(65536):
        sink.write(data)
        if data.endswith(b"\n"):
            return
    raise OSError("Incomplete Realization Graph response")


def _copy_capture(sink, header, source):
    sink.write(json.dumps(header).encode() + b"\n")
    if "error" in header:
        raise _CaptureRefused()
    for line in source:
        if line == _TERMINATOR:
            return
        sink.write(line)
    raise OSError("Incomplete Project capture response")


class _Request(StreamRequestHandler):
    wbufsize = 65536

    def handle(self):
        try:
            request = json.loads(self.rfile.readline())
            self.server.dispatch(request, self.wfile)
        except _CaptureRefused:
            return
        except OSError, RuntimeError, ValueError, TypeError, KeyError:
            _LOG.exception("Project source request failed")


class _SourceServer(UnixStreamServer):
    def __init__(self, path, args, snapshot):
        self._root = args.project_root
        self._control = args.control_root
        self._snapshot = str(snapshot)
        self._graph = JsonLineClient(
            REALIZATION_PROJECTION_MODULE, self._root, name="Realization Graph"
        )
        self._capture = None
        self._lock = threading.Lock()
        self._stopping = False
        super().__init__(str(path), _Request)

    def dispatch(self, request, sink):
        operation = request["operation"]
        if operation in _CAPTURE:
            binding = request["binding"]
            if (
                binding["root"] != self._root
                or binding["control_root"] != self._control
            ):
                raise ValueError("Source capture Project binding changed")
            self._capture_request(request, sink)
        elif operation in _GRAPH:
            if (
                request.get("control_root", f"{self._root}/{self._control}")
                != f"{self._root}/{self._control}"
                or request.get("structure_snapshot", self._snapshot)
                != self._snapshot
            ):
                raise ValueError("Realization Graph Project binding changed")
            self._graph.request(
                request, copy_response=partial(_copy_graph, sink)
            )
        else:
            raise ValueError("Unknown Project source operation")

    def startup_capture(self, binding, sink):
        request = capture_request(binding.selection, binding.status_domains)
        try:
            self.dispatch(request, sink)
        except _CaptureRefused as error:
            raise ValueError(
                "The admitted Project changed during startup"
            ) from error

    def startup_graph(self, binding, channel):
        self.dispatch(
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
            channel,
        )
        channel.flush()

    def _capture_request(self, request, sink):
        with closing(capture_worker(request["operation"])) as worker:
            with self._lock:
                if self._stopping:
                    raise RuntimeError("Project source service closed")
                self._capture = worker
            try:
                worker.request(
                    request, read_stream=partial(_copy_capture, sink)
                )
                sink.write(_TERMINATOR)
            finally:
                with self._lock:
                    self._capture = None

    def stop(self):
        with self._lock:
            self._stopping = True
            capture = self._capture
        self._graph.close()
        if capture is not None:
            capture.close()
        self.shutdown()


@contextmanager
def source_dispatch(path, args, snapshot):
    with _SourceServer(path, args, snapshot) as server:
        thread = threading.Thread(
            target=server.serve_forever,
            name="project-source-providers",
            daemon=True,
        )
        thread.start()
        try:
            yield server
        finally:
            server.stop()
            thread.join()
