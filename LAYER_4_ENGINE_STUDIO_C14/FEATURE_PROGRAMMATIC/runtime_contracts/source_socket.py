"""Read streaming projection facts from an admitted local provider."""

from contextlib import contextmanager
import json
import socket

from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

SOURCE_SOCKET_NAME = "source.sock"


class SourceSocket:
    def __init__(self, path):
        self._path = path

    @contextmanager
    def stream(self, request):
        try:
            with socket.socket(socket.AF_UNIX) as channel:
                if request["operation"] != "capture":
                    channel.settimeout(runtime_timeout("work"))
                channel.connect(str(self._path))
                channel.sendall(json.dumps(request).encode() + b"\n")
                with channel.makefile("rb") as stream:
                    yield stream
        except OSError as error:
            raise RuntimeError(
                "Project source provider unavailable"
            ) from error

    def request(self, request, *, read_stream=None):
        with self.stream(request) as stream:
            line = stream.readline()
            if not line.endswith(b"\n"):
                raise ValueError("Incomplete source response")
            response = json.loads(line)
            if read_stream is not None:
                return read_stream(response, stream)
            return response
