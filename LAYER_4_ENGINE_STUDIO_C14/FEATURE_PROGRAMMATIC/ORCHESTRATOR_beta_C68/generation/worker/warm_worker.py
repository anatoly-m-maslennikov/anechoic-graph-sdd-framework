"""Private client for the optional warm Worker broker."""

import json
import os
import socket
import time

from FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.generation.worker.worker_reply import (
    parse_worker_result,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

MAX_REPLY_BYTES = 16 * 1024 * 1024


class WarmLifecycleUnavailable(RuntimeError):
    """The worker did not accept a lifecycle write."""


class WarmCapture:
    def __init__(self, socket, pid):
        self.socket = socket
        self.pid = pid

    def alive(self):
        try:
            return os.getpgid(self.pid) == self.pid
        except ProcessLookupError:
            return False

    def cancel(self):
        self.socket.shutdown(socket.SHUT_WR)


def _line(sock, limit, *, deadline=None, single_byte=False):
    data = bytearray()
    while len(data) <= limit:
        if deadline is not None:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Worker start deadline exceeded")
            sock.settimeout(remaining)
        chunk_size = 1 if single_byte else min(65536, limit + 1 - len(data))
        chunk = sock.recv(chunk_size)
        if not chunk:
            raise ValueError("Worker closed the connection")
        data.extend(chunk)
        if b"\n" in data:
            line, extra = data.split(b"\n", 1)
            if extra or len(line) > limit:
                raise ValueError("Invalid worker reply")
            return json.loads(line)
    raise ValueError("Worker reply too large")


def _accepted_capture(sock, ack):
    if not isinstance(ack, dict) or set(ack) != {"accepted", "pid"}:
        raise ValueError("Invalid Worker acceptance")
    pid = ack["pid"]
    if (
        ack["accepted"] is not True
        or type(pid) is not int
        or not 0 < pid < 2**31
    ):
        raise ValueError("Invalid Worker acceptance")
    return WarmCapture(sock, pid)


def request(socket_path, load_seconds, binding, reuse, paths, register):
    """Return the worker payload, or None when the broker cannot serve it."""
    try:
        load_seconds = runtime_timeout("request")
        start_by = (
            None if load_seconds is None else time.monotonic() + load_seconds
        )
        payload = {
            "kind": "ticket_delta",
            "start_by": start_by,
            "binding": binding,
            "reuse": reuse,
            "paths": paths,
        }
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
            if start_by is not None:
                sock.settimeout(max(0.0, start_by - time.monotonic()))
            sock.connect(socket_path)
            sock.sendall(json.dumps(payload, allow_nan=False).encode() + b"\n")
            ack = _line(sock, 1024, deadline=start_by, single_byte=True)
            sock.settimeout(None)
            if not register(_accepted_capture(sock, ack)):
                return None
            reply = _line(sock, MAX_REPLY_BYTES)
            if not isinstance(reply, dict) or set(reply) != {"result"}:
                return None
            return reply["result"]
    except OSError, ValueError, TypeError, OverflowError:
        return None


def run_lifecycle(socket_path, load_seconds, request, register, timeout):
    load_seconds = runtime_timeout("request")
    start_by = (
        None if load_seconds is None else time.monotonic() + load_seconds
    )
    payload = {
        "kind": "indexed_lifecycle",
        "start_by": start_by,
        "request": request,
    }
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(load_seconds)
        try:
            sock.connect(socket_path)
        except OSError as error:
            raise WarmLifecycleUnavailable(
                "Warm lifecycle Worker is unavailable"
            ) from error
        sock.sendall(json.dumps(payload, allow_nan=False).encode() + b"\n")
        ack = _line(sock, 1024, deadline=start_by, single_byte=True)
        if ack == {"accepted": False}:
            raise WarmLifecycleUnavailable(
                "Warm lifecycle Worker refused the request"
            )
        if not register(_accepted_capture(sock, ack)):
            raise RuntimeError("Orchestrator stopped during lifecycle write")
        sock.settimeout(timeout)
        reply = _line(sock, MAX_REPLY_BYTES)
        if not isinstance(reply, dict) or set(reply) != {"result"}:
            raise ValueError("Invalid warm lifecycle Worker reply")
        return reply["result"]


def validated_result(
    socket_path, load_seconds, binding, reuse, paths, register
):
    result = request(
        socket_path, load_seconds, binding, reuse, paths, register
    )
    if result is None:
        return None
    try:
        result = parse_worker_result(json.dumps(result), reuse, paths)
        return result if "base_generation" in result else None
    except ValueError, TypeError, KeyError:
        return None
