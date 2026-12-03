"""Own and settle one compiler and its process group."""

import os
from pathlib import Path
import signal
import subprocess
import sys
from threading import Event, Lock
from time import sleep


_BOOTSTRAP = Path(__file__).with_name("compiler_job_child.py")


def _bootstrap(*arguments):
    return [sys.executable, "-I", "-S", str(_BOOTSTRAP), *map(str, arguments)]


class CompilerGroup:
    def __init__(self):
        self._supervisor = os.getpgrp()
        self._anchor = subprocess.Popen(
            _bootstrap("anchor", self._supervisor),
            process_group=0,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            bufsize=0,
        )
        self.pgid = self._anchor.pid
        self._detached = False
        self._released = False

    def detach(self):
        if not self._detached:
            self._anchor.stdin.write(b"D")
            if self._anchor.stdout.read(1) != b"D":
                raise RuntimeError("Compiler group anchor did not detach")
            self._check_live_anchor()
            self._detached = True

    def _check_owned_pid(self):
        if self._released:
            raise RuntimeError("Compiler group ownership already released")
        return os.waitid(
            os.P_PID, self.pgid, os.WEXITED | os.WNOHANG | os.WNOWAIT
        )

    def _check_live_anchor(self):
        if (
            self._check_owned_pid() is not None
            or os.getpgid(self.pgid) != self._supervisor
        ):
            raise RuntimeError("Compiler group anchor is unavailable")

    def _signal(self, sig):
        try:
            os.killpg(self.pgid, sig)
        except ProcessLookupError:
            return False
        return True

    def terminate(self):
        if not self._detached:
            self.detach()
        self._check_owned_pid()
        return self._signal(signal.SIGKILL)

    def has_members(self):
        self._check_owned_pid()
        return self._signal(0)

    def release(self):
        self._check_live_anchor()
        if self.has_members():
            return False
        self._check_live_anchor()
        self._release_grip()
        return True

    def _release_grip(self):
        self._released = True
        try:
            self._anchor.stdin.write(b"R")
        finally:
            self._anchor.stdin.close()
            self._anchor.stdout.close()
            status = self._anchor.wait()
        if status:
            raise RuntimeError("Compiler group anchor release failed")

    def close_unjoined(self):
        """Reap the anchor when the compiler gate never opened."""
        self._released = True
        self._anchor.stdin.close()
        self._anchor.stdout.close()
        self._anchor.wait()


class CompilerJob:
    def __init__(self, command, cwd, env, input_bytes):
        if not command or not os.path.isabs(command[0]):
            raise ValueError(
                "The compiler worker requires an absolute executable"
            )
        self._lock = Lock()
        self._group = CompilerGroup()
        self._gate = None
        self._started = False
        self._cancelled = False
        self._settled = False
        self.finished = Event()
        self.settlement_error = None
        try:
            self._spawn(command, cwd, env, input_bytes)
        except BaseException:
            self._group.close_unjoined()
            raise

    def _spawn(self, command, cwd, env, input_bytes):
        reader, self._gate = os.pipe()
        try:
            self.process = subprocess.Popen(
                _bootstrap("start", reader, *command),
                cwd=cwd,
                env=env,
                stdin=subprocess.DEVNULL
                if input_bytes is None
                else subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                pass_fds=(reader,),
                process_group=self._group.pgid,
            )
        except BaseException:
            self._close_gate()
            raise
        finally:
            os.close(reader)

    def _close_gate(self):
        if self._gate is not None:
            os.close(self._gate)
            self._gate = None

    def admit(self, stopped=None):
        with self._lock:
            if self._cancelled or self._gate is None:
                return
            if stopped is not None and stopped.is_set():
                self._cancelled = True
                self._close_gate()
                return
            self._group.detach()
            if stopped is not None and stopped.is_set():
                self._cancelled = True
                self._close_gate()
                return
            self._started = True
            try:
                if os.write(self._gate, b"A") != 1:
                    raise OSError("Compiler admission was not written")
            finally:
                self._close_gate()

    def request_stop(self):
        with self._lock:
            if self._settled or self._cancelled:
                return
            if not self._started:
                self._cancelled = self.process.poll() is None
                self._close_gate()
            elif self.process.poll() is None or self._group.has_members():
                self._cancelled = self._group.terminate()

    def settle(self, *, interrupted=False):
        if self._settled:
            return self._cancelled
        if interrupted:
            with self._lock:
                self._close_gate()
                if self._started:
                    self._group.terminate()
        self.process.wait()
        self._close_pipes()
        while not self._try_release():
            sleep(0.02)
        return self._cancelled

    def _close_pipes(self):
        for pipe in (
            self.process.stdin,
            self.process.stdout,
            self.process.stderr,
        ):
            if pipe is not None:
                pipe.close()

    def _try_release(self):
        with self._lock:
            if not self._started:
                self._group.close_unjoined()
            elif not self._group.release():
                return False
            self._settled = True
            return True
