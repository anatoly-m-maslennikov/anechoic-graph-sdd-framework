"""Transport for Studio contracts backed by a private child process."""

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from threading import Lock

from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

_ENGINE = Path(__file__).resolve().parents[2]


class JsonLineClient:
    """Use a private socket pair to exchange JSON records with one child."""

    def __init__(self, module, *args, name, timeout_name="work"):
        self._name = name
        self._timeout_name = timeout_name
        self._command = [sys.executable, "-B", "-P", "-m", module, *args]
        self._lock = Lock()
        self._connection = None
        self._responses = None
        self._process = None
        self._closed = False

    def _start(self):
        parent, child = socket.socketpair()
        try:
            parent.settimeout(
                runtime_timeout(self._timeout_name)
                if self._timeout_name is not None
                else None
            )
            env = {
                **{k: v for k, v in os.environ.items() if k != "PYTHONHOME"},
                "PYTHONPATH": str(_ENGINE),
            }
            process = subprocess.Popen(
                self._command,
                cwd=_ENGINE.parent,
                env=env,
                stdin=child,
                stdout=child,
            )
        except BaseException:
            parent.close()
            raise
        finally:
            child.close()
        self._connection, self._responses, self._process = (
            parent,
            parent.makefile("rb"),
            process,
        )

    def request(
        self,
        request,
        *,
        json_default=None,
        records=None,
        read_stream=None,
        copy_response=None,
    ):
        with self._lock:
            if self._closed:
                raise RuntimeError(f"{self._name} service closed")
            if self._connection is None:
                self._start()
            if self._closed:
                self._stop()
                raise RuntimeError(f"{self._name} service closed")
            try:
                self._connection.sendall(
                    json.dumps(request, default=json_default).encode("utf-8")
                    + b"\n"
                )
                if records is not None:
                    for record in records:
                        self._connection.sendall(
                            json.dumps(record).encode("utf-8") + b"\n"
                        )
                    self._connection.sendall(b"null\n")
                if copy_response is not None:
                    try:
                        return copy_response(self._responses)
                    except BaseException:
                        self._stop()
                        raise
                response = json.loads(self._responses.readline())
                if read_stream is not None:
                    response = read_stream(response, self._responses)
                    self._verify_completion()
            except (OSError, UnicodeError, json.JSONDecodeError) as error:
                self._stop()
                raise RuntimeError(
                    f"{self._name} service unavailable"
                ) from error
            return response

    def _verify_completion(self):
        if self._responses.read(1) or self._process.wait(
            timeout=runtime_timeout("shutdown")
        ):
            raise RuntimeError(
                f"{self._name} service returned incomplete data"
            )

    def _stop(self):
        if self._responses is not None:
            self._responses.close()
            self._connection.close()
            self._responses = self._connection = None
        if self._process is not None:
            try:
                self._process.wait(timeout=runtime_timeout("shutdown"))
            except subprocess.TimeoutExpired:
                self._process.terminate()
                try:
                    self._process.wait(timeout=runtime_timeout("shutdown"))
                except subprocess.TimeoutExpired:
                    self._process.kill()
                    self._process.wait()
            self._process = None

    def close(self):
        self._closed = True
        connection = self._connection
        if connection is not None:
            try:
                connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        with self._lock:
            self._stop()
