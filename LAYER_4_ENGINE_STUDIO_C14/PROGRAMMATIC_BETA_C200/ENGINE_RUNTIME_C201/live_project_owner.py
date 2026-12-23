"""Private, single-use C201 owner of a real C202 child and C211 staging cursor.

Only trusted admission/fixture code constructs LiveProjectAdmission. No public
Project selection, production grant issuer, or readiness publication lives here.
"""

import http.client
import json
import socket
import subprocess
from threading import RLock
import time
from types import SimpleNamespace
from uuid import uuid4

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._c209 import (
    C209Adapter, DatabaseOutcomeUnknown,
)
from ..LIBRARIES.schema_setup import OWNED_TABLES, OwnerSetupReceipt
from ._live_admission import LiveProjectAdmission
from ._staging_binding import ProjectStagingBinding, identifier
from .project_staging_runtime import ProjectStagingRuntime


class ServerUnavailable(RuntimeError):
    """The owned C202 exited, failed readiness, or returned the wrong instance."""


class StartupUncertain(RuntimeError):
    """A provision may have committed; no automatic reopen/retry is safe."""


class _HealthHTTP(http.client.HTTPConnection):
    def __init__(self, path):
        super().__init__("private", timeout=0.5)
        self.path = str(path)

    def connect(self):
        stream = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        stream.settimeout(self.timeout)
        try:
            stream.connect(self.path)
        except OSError:
            stream.close()
            raise
        self.sock = stream


class LiveProjectOwner:
    """Starts once; stop must settle watcher before child, even after failure."""

    def __init__(self, admission: LiveProjectAdmission, *, watcher_factory=None):
        admission.verify()
        self.admission = admission
        self._watcher_factory = watcher_factory
        self.process = None
        self.staging = None
        self._started = False
        self._stopped = False
        self._lifecycle = RLock()
        self.uncertain = False

    def _adapter(self, context):
        selected = self.admission
        credential = SimpleNamespace(socket_path=selected.socket_path, instance_id=selected.scope.instance_id,
                                     component="C209", token=selected.c209_bearer,
                                     operations=("create_database", "open_database", "execute_query",
                                                 "execute_query_batch"))
        return C209Adapter(selected.socket_path, context, credential=credential,
                           server_instance=selected.server_instance)

    def _health(self):
        selected = self.admission
        connection = _HealthHTTP(selected.socket_path)
        try:
            connection.request("POST", "/health", "{}", headers={
                "Content-Type": "application/json", "X-Anechoic-Component": "C201",
                "Authorization": "Bearer " + selected.runtime_token,
            })
            response = connection.getresponse()
            body = response.read(4097)
            if len(body) > 4096 or response.status != 200:
                raise ServerUnavailable("C202 health refused or oversized")
            try:
                payload = json.loads(body)
            except (UnicodeError, ValueError) as error:
                raise ServerUnavailable("C202 health reply is not JSON") from error
            if (not isinstance(payload, dict) or payload.keys() != {"ready", "server_instance"}
                    or payload["ready"] is not True or payload["server_instance"] != selected.server_instance):
                raise ServerUnavailable("C202 health instance or readiness mismatch")
        finally:
            connection.close()

    def _alive(self):
        if self.process is None or self.process.poll() is not None:
            raise ServerUnavailable("Owned C202 child exited")

    def _await_health(self, timeout):
        deadline = time.monotonic() + timeout
        while True:
            self._alive()
            try:
                self._health()
            except (FileNotFoundError, ConnectionRefusedError, ConnectionResetError, TimeoutError):
                if time.monotonic() >= deadline:
                    raise ServerUnavailable("C202 readiness deadline exceeded") from None
                time.sleep(min(0.03, max(0, deadline - time.monotonic())))
                continue
            self._alive()
            return

    def start(self, mode, attempt_id, generation, *, readiness_timeout=5):
        with self._lifecycle:
            return self._start(mode, attempt_id, generation, readiness_timeout)

    def _install_loader_catalog(self, adapter, writer, mode):
        invocation = "loader-setup-" + uuid4().hex
        install = self.admission.catalog
        if not callable(install):
            raise RuntimeError("C211 catalog installer was not admitted")
        settled = install(adapter, writer, mode, invocation)
        if (not isinstance(settled, OwnerSetupReceipt) or settled.owner != "C211"
                or settled.basis != self.admission.catalog_basis or settled.writer != writer
                or settled.writer.original_component != "C211"
                or set(settled.tables) != OWNED_TABLES["C211"] or len(settled.tables) != len(OWNED_TABLES["C211"])
                or settled.transaction_id != f"{invocation}/schema" or not settled.commit_id):
            raise RuntimeError("C211 catalog setup did not return the expected owner receipt")
        return settled

    def _prepare_staging(self, mode, attempt_id, generation):
        selected = self.admission
        self._alive()
        if mode == "fresh":
            self._adapter(selected.create).provision_database("create-" + uuid4().hex)
        # Existing-only reopen: the first DB action is open, not create.
        self._alive()
        writer_adapter = self._adapter(selected.writer)
        writer = writer_adapter.open_write("writer-" + uuid4().hex)
        self._alive()
        self._install_loader_catalog(writer_adapter, writer, mode)
        binding = ProjectStagingBinding(selected.project_root, selected.control_root, selected.scope,
                                        writer_adapter, writer, selected.statement, selected.batch,
                                        project_declaration=selected.project_declaration)
        binding.verify()
        self._alive()
        self.staging = ProjectStagingRuntime(binding, _watcher_factory=self._watcher_factory)
        result = self.staging.start(attempt_id, generation)
        self._alive()
        return result

    def _start(self, mode, attempt_id, generation, readiness_timeout):
        if self._started or self._stopped:
            raise RuntimeError("This private C201 owner is single-use")
        self._started = True
        selected = self.admission
        selected.verify()
        if mode not in ("fresh", "reopen") or not 0 < readiness_timeout <= 30:
            raise ValueError("Explicit startup mode and bounded readiness timeout required")
        if not identifier(attempt_id) or not identifier(generation):
            raise ValueError("Invalid staging identity")
        env = {**selected.environment, "ANECHOIC_C202_RUNTIME_TOKEN": selected.runtime_token}
        self.process = subprocess.Popen([str(selected.binary), "--c202", str(selected.socket_path),
                                         str(selected.grant_file)], cwd=selected.socket_path.parent, env=env)
        try:
            self._await_health(readiness_timeout)
            return self._prepare_staging(mode, attempt_id, generation)
        except DatabaseOutcomeUnknown as error:
            self.uncertain = True
            raise StartupUncertain("C202 startup write outcome unknown; no automatic replay") from error
        except BaseException:
            if self.staging is None or not self.staging.status.active:
                self.stop()
            raise

    def poll(self, attempt_id, generation, timeout=0.0):
        with self._lifecycle:
            if self._stopped or self.staging is None:
                raise RuntimeError("No active staging owner")
            self._alive()
            return self.staging.poll(attempt_id, generation, timeout)

    def stop(self):
        with self._lifecycle:
            return self._stop()

    def _stop(self):
        if self._stopped:
            return self.staging.status if self.staging is not None else None
        if self.staging is not None:
            status = self.staging.stop()  # A failed close retains the child and ownership.
        else:
            status = None
        if self.process is not None:
            if self.process.poll() is None:
                self.process.terminate()
            try:
                self.process.wait(timeout=8)
            except subprocess.TimeoutExpired as error:
                self.process.kill()
                self.process.wait(timeout=8)
                raise ServerUnavailable("C202 did not settle graceful shutdown") from error
        self._stopped = True
        return status
