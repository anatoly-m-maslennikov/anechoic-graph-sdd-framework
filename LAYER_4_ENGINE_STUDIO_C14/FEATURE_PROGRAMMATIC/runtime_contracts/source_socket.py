"""Read streaming projection facts from an admitted local provider."""

import json
import socket

from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

SOURCE_SOCKET_NAME = "source.sock"


class SourceSocket:
    def __init__(self, path):
        self._path = path

    def request(self, request, *, read_stream=None):
        try:
            with socket.socket(socket.AF_UNIX) as channel:
                if request["operation"] != "capture":
                    channel.settimeout(runtime_timeout("work"))
                channel.connect(str(self._path))
                channel.sendall(json.dumps(request).encode() + b"\n")
                with channel.makefile("rb") as stream:
                    line = stream.readline()
                    if not line.endswith(b"\n"):
                        raise ValueError("Incomplete source response")
                    response = json.loads(line)
                    if read_stream is not None:
                        return read_stream(response, stream)
                    return response
        except OSError as error:
            raise RuntimeError(
                "Project source provider unavailable"
            ) from error
