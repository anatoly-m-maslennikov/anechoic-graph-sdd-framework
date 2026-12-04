"""Transport for Studio contracts backed by a private child process."""

from contextlib import suppress
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from threading import Lock

_ENGINE = Path(__file__).resolve().parents[2]


class JsonLineClient:
    """Use a private socket pair to exchange JSON records with one child."""

    def __init__(self, module, *args, name):
        self._name = name
        self._command = [sys.executable, "-B", "-P", "-m", module, *args]
        self._lock = Lock()
        self._owner = Lock()
        self._connection = None
        self._responses = None
        self._process = None
        self._closed = False
        self._stopping = False
        self._capture_settled = None
        self._capture_wait_reported = False

    def _start(self):
        parent, child = socket.socketpair()
        with child:
            try:
                self._register_socket(parent)
            except BaseException:
                parent.close()
                raise
            process = self._spawn(child)
        with self._owner:
            self._process = process
            if self._stopping:
                self._signal_child()
                raise self._unavailable()

    def _register_socket(self, parent):
        with self._owner:
            if self._stopping:
                raise self._unavailable()
            self._responses = parent.makefile("rb")
            self._connection = parent

    def _spawn(self, child):
        env = {
            **{k: v for k, v in os.environ.items() if k != "PYTHONHOME"},
            "PYTHONPATH": str(_ENGINE),
        }
        return subprocess.Popen(
            self._command,
            cwd=_ENGINE.parent,
            env=env,
            stdin=child,
            stdout=child,
        )

    def _unavailable(self):
        return RuntimeError(f"{self._name} service unavailable")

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
            with self._owner:
                if self._closed:
                    raise RuntimeError(f"{self._name} service closed")
            try:
                if self._connection is None:
                    self._start()
                self._send_request(request, json_default, records)
                return self._read_response(read_stream, copy_response)
            except (OSError, UnicodeError, json.JSONDecodeError) as error:
                self._terminal_close()
                raise self._unavailable() from error
            except KeyboardInterrupt, SystemExit:
                self._interrupt()
                self._dispose()
                raise
            except BaseException:
                self._terminal_close()
                raise

    def _send_request(self, request, json_default, records):
        self._connection.sendall(
            json.dumps(request, default=json_default).encode("utf-8") + b"\n"
        )
        if records is not None:
            for record in records:
                self._connection.sendall(
                    json.dumps(record).encode("utf-8") + b"\n"
                )
            self._connection.sendall(b"null\n")

    def _read_response(self, read_stream, copy_response):
        if copy_response is not None:
            return copy_response(self._responses)
        line = self._responses.readline()
        if not line.endswith(b"\n"):
            raise self._unavailable()
        response = json.loads(line)
        if read_stream is not None:
            response = read_stream(response, self._responses)
            self._verify_completion()
        return response

    def _verify_completion(self):
        if self._responses.read(1) or self._process.wait():
            raise RuntimeError(
                f"{self._name} service returned incomplete data"
            )

    def _signal_child(self):
        if self._process is not None:
            with suppress(ProcessLookupError):
                self._process.terminate()

    def _interrupt(self):
        with self._owner:
            self._closed = True
            if not self._stopping:
                self._stopping = True
                if self._connection is not None:
                    with suppress(OSError):
                        self._connection.shutdown(socket.SHUT_RDWR)
                self._signal_child()

    def _dispose(self):
        with self._owner:
            connection, responses = self._connection, self._responses
            self._connection = self._responses = None
        settled = None
        try:
            if connection is not None:
                self._close_socket(connection, responses)
        finally:
            if self._process is not None:
                pid = self._process.pid
                status = self._process.wait()
                with self._owner:
                    self._process = None
                    if self._name == "Project capture":
                        self._capture_settled = (pid, status)
                settled = pid, status
        return settled

    @staticmethod
    def _close_socket(connection, responses):
        try:
            with suppress(OSError):
                connection.shutdown(socket.SHUT_WR)
            responses.close()
        finally:
            connection.close()

    def _fence(self):
        with self._owner:
            self._closed = True

    @property
    def settlement(self):
        """Return the observed capture child wait, when one has completed."""
        with self._owner:
            return self._capture_settled

    def _terminal_close(self):
        self._fence()
        self._dispose()

    def close(self):
        """Fence new requests, then drain the admitted exchange via EOF."""
        self._fence()
        with self._lock:
            self._dispose()
        if self._name == "Project capture":
            with self._owner:
                settled = self._capture_settled
                report = (
                    settled is not None
                    and settled[1] != 0
                    and not self._capture_wait_reported
                )
                if report:
                    self._capture_wait_reported = True
            if report:
                with suppress(Exception):
                    os.write(
                        2,
                        (
                            "C30_CAPTURE_WAIT "
                            + json.dumps(
                                {
                                    "owner_pid": os.getpid(),
                                    "child_pid": settled[0],
                                    "status": settled[1],
                                }
                            )
                            + "\n"
                        ).encode(),
                    )

    def stop(self):
        """Interrupt the exact exchange before waiting for the request lock."""
        self._interrupt()
        with self._lock:
            settled = self._dispose()
        if self._name == "Project admission":
            with suppress(Exception):
                os.write(
                    2,
                    (
                        "C53_ADMISSION_WAIT "
                        + json.dumps(
                            {
                                "owner_pid": os.getpid(),
                                "child_pid": settled[0] if settled else None,
                                "status": settled[1] if settled else None,
                            }
                        )
                        + "\n"
                    ).encode(),
                )
