"""Launch the native owner of the Project database before the Python producer."""

from contextlib import contextmanager, suppress
import json
import os
from pathlib import Path
from secrets import token_urlsafe
import stat
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from uuid import uuid4

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.project_session import ProjectSessionGrant
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import open_read
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.framework_database__pub import (
    prepare_framework_database,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.project_database__pub import (
    provision_live_project_database,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)

from ._generation_router import GenerationRouter
from ._selected_startup import _executable
from .selected_publication import _SelectedCredential


class LiveQueryOwner:
    """Own one live kernel and all Workbench Result leases for it."""

    def __init__(self, selection, directory):
        self.socket = directory / "query.sock"
        self.instance = selection.instance_id
        self.scope = (self.instance, str(selection.root), selection.manifest_sha256)
        self.database = provision_live_project_database(selection.root)
        self.credential = _SelectedCredential(
            self.socket, self.instance, "C45",
            ("check", "run", "page", "pin", "unpin", "drop"),
            token_urlsafe(32),
        )
        self.catalog_credential = _SelectedCredential(
            self.socket, self.instance, "C111", ("select",), token_urlsafe(32)
        )
        self.session_grant = ProjectSessionGrant(
            self.database, self.socket, self.instance, token_urlsafe(32)
        )
        framework = prepare_framework_database()
        grant_file = directory / "grants.json"
        fd = os.open(grant_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        grants = (self.credential, self.catalog_credential, self.session_grant)
        with os.fdopen(fd, "w") as handle:
            json.dump({
                "instance_id": self.instance,
                "framework_path": str(framework) if framework is not None else None,
                "grants": [
                    {"component": grant.component, "token": grant.token,
                     "operations": grant.operations}
                    for grant in grants
                ],
            }, handle)
        extensions = Path(os.environ.get("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY", ""))
        if not extensions.is_absolute() or not extensions.is_dir():
            raise WorkbenchUnavailableError("C115 extension directory is unavailable")
        self.router = GenerationRouter(self.scope)
        self.process = subprocess.Popen([
            str(_executable()), str(self.database), str(self.socket), self.instance,
            str(grant_file), str(extensions), "--project-database",
        ], stdin=subprocess.DEVNULL, stdout=2)

    def ready(self):
        deadline = monotonic() + 30
        while self.process.poll() is None and monotonic() < deadline:
            if self.socket.exists():
                info = self.socket.lstat()
                if not stat.S_ISSOCK(info.st_mode) or info.st_uid != os.getuid():
                    raise WorkbenchUnavailableError("C115 socket identity changed")
                reader = open_read(self.socket, self.instance, credential=self.credential)
                if not reader.operation("check", ["SELECT 1"], {}).get("valid"):
                    raise WorkbenchUnavailableError("C115 query admission failed")
                self.router.activate(self)
                return
            sleep(0.05)
        raise WorkbenchUnavailableError("C115 could not open the live Project database")

    def bind(self, client):
        client._query_owner = self
        client._query_router = self.router
        client._query_process = self.process
        client._query_launch_id = str(uuid4())

    def refresh(self):
        if self.process.poll() is not None:
            raise WorkbenchUnavailableError("Live Project database owner exited")

    def result_control(self, query_id, operation):
        self.router.result_control(query_id, operation)

    @contextmanager
    def lifecycle_generation(self):
        with self.router.active_lease() as database:
            yield database

    def close(self):
        if self.process.poll() is None:
            with suppress(ProcessLookupError):
                self.process.terminate()
        return self.process.wait()


@contextmanager
def live_project_kernel(selection):
    with TemporaryDirectory(prefix="an-live-db-", dir="/tmp") as directory:
        kernel = LiveQueryOwner(selection, Path(directory).resolve())
        try:
            kernel.ready()
            yield kernel
        finally:
            kernel.close()
