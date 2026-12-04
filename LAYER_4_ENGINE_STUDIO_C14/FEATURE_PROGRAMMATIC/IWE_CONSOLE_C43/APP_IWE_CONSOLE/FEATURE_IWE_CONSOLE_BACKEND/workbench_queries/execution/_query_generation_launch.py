"""Bind the Selected query process to a Python-owned closed generation."""

import json
import os
import stat
import subprocess
from contextlib import contextmanager, suppress
from hashlib import sha256
from pathlib import Path
from secrets import token_urlsafe
from time import sleep
from uuid import UUID, uuid4

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import open_read
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    WorkbenchUnavailableError,
)

from ._generation_router import GenerationRouter
from ._selected_startup import _executable
from .selected_publication import _SelectedCredential


def _source_generation(receipt):
    value = receipt.get("source_generation")
    try:
        if not isinstance(value, str) or str(UUID(value)) != value:
            raise ValueError("Invalid source generation")
    except ValueError as error:
        raise WorkbenchUnavailableError(
            "Generation source basis is unavailable"
        ) from error
    return value


class QueryGeneration:
    def __init__(self, producer, binding):
        self.instance = binding.selection.instance_id
        admitted = producer._admitted
        if (
            admitted.instance_id != self.instance
            or admitted.root != binding.selection.root
            or admitted.manifest_sha256 != binding.selection.manifest_sha256
        ):
            raise WorkbenchUnavailableError(
                "Generation Project binding changed"
            )
        receipt = producer.write_request("snapshot_generation")
        if not isinstance(receipt, dict):
            raise WorkbenchUnavailableError("Generation receipt is invalid")
        expected = {
            "instance_id": self.instance,
            "project_root": str(admitted.root),
            "manifest_sha256": admitted.manifest_sha256,
            "model_pin": list(producer._model_pin),
            "structure_sha256": sha256(
                producer.lifecycle_snapshot.read_bytes()
            ).hexdigest(),
        }
        mismatched = [
            key for key, value in expected.items() if receipt.get(key) != value
        ]
        if mismatched:
            raise WorkbenchUnavailableError(
                "Generation binding changed: " + ", ".join(mismatched)
            )
        path = Path(receipt["path"])
        parent = producer.database_socket.parent
        if (
            path.parent != parent
            or not path.is_absolute()
            or path.is_symlink()
        ):
            raise WorkbenchUnavailableError("Generation path is unavailable")
        info = path.stat()
        if (info.st_dev, info.st_ino, info.st_size) != (
            receipt["device"],
            receipt["inode"],
            receipt["size"],
        ):
            raise WorkbenchUnavailableError("Generation identity changed")
        digest = sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() != receipt["sha256"]:
            raise WorkbenchUnavailableError("Generation digest changed")
        self.source_generation = _source_generation(receipt)
        self.generation_digest = receipt["sha256"]
        self.database = path
        self.database_identity = (info.st_dev, info.st_ino)
        self.scope = (
            self.instance,
            expected["project_root"],
            expected["manifest_sha256"],
        )
        self.socket = parent / ("query-" + uuid4().hex + ".sock")
        self.socket_identity = None
        token = token_urlsafe(32)
        catalog_token = token_urlsafe(32)
        self.credential = _SelectedCredential(
            self.socket,
            self.instance,
            "C45",
            ("check", "run", "page", "pin", "unpin", "drop"),
            token,
        )
        self.catalog_credential = _SelectedCredential(
            self.socket, self.instance, "C111", ("select",), catalog_token
        )
        grant = parent / ("query-grant-" + uuid4().hex + ".json")
        fd = os.open(grant, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as stream:
            json.dump(
                {
                    "instance_id": self.instance,
                    "grants": [
                        {
                            "component": "C45",
                            "token": token,
                            "operations": [
                                "check",
                                "run",
                                "page",
                                "pin",
                                "unpin",
                                "drop",
                            ],
                        },
                        {
                            "component": "C111",
                            "token": catalog_token,
                            "operations": ["select"],
                        },
                    ],
                },
                stream,
            )
        self.grant = grant
        grant_info = grant.lstat()
        self.grant_identity = (grant_info.st_dev, grant_info.st_ino)
        extensions = Path(
            os.environ.get("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY", "")
        )
        if not extensions.is_absolute() or not extensions.is_dir():
            raise WorkbenchUnavailableError(
                "C115 extension directory is unavailable"
            )
        value = receipt.get("history_directory")
        if not isinstance(value, str):
            raise WorkbenchUnavailableError(
                "Query history directory is unavailable"
            )
        log_dir = Path(value)
        allowed = {
            admitted.root / ".anechoic_runtime" / name / "query_log" / "duckdb"
            for name in ("iwe_console", "workbench")
        }
        try:
            log_info = log_dir.lstat()
            safe = (
                log_dir in allowed
                and stat.S_ISDIR(log_info.st_mode)
                and log_info.st_uid == os.getuid()
                and not log_info.st_mode & 0o077
                and log_dir.resolve(strict=True) == log_dir
            )
        except OSError as error:
            raise WorkbenchUnavailableError(
                "Query history directory is unavailable"
            ) from error
        if not safe:
            raise WorkbenchUnavailableError(
                "Query history directory is unsafe"
            )
        child_env = os.environ.copy()
        child_env["ANECHOIC_C115_QUERY_LOG_DIR"] = str(log_dir)
        self.process = subprocess.Popen(
            [
                str(_executable()),
                str(path),
                str(self.socket),
                self.instance,
                str(grant),
                str(extensions),
                "--query-generation",
            ],
            stdin=subprocess.DEVNULL,
            stdout=2,
            env=child_env,
        )

    def ready(self):
        while self.process.poll() is None:
            if self.socket.exists():
                reader = open_read(
                    self.socket, self.instance, credential=self.credential
                )
                result = reader.operation("check", ["SELECT 1"], {})
                if not result.get("valid"):
                    raise WorkbenchUnavailableError(
                        "C115 query admission failed"
                    )
                info = self.socket.lstat()
                if (
                    not stat.S_ISSOCK(info.st_mode)
                    or info.st_uid != os.getuid()
                ):
                    raise WorkbenchUnavailableError(
                        "C115 socket identity changed"
                    )
                self.socket_identity = (info.st_dev, info.st_ino)
                return
            sleep(0.05)
        raise WorkbenchUnavailableError(
            "C115 query process exited during startup"
        )

    def close(self):
        if self.process.poll() is None:
            with suppress(ProcessLookupError):
                self.process.terminate()
        status = self.process.wait()
        for path, identity in (
            (self.socket, self.socket_identity),
            (self.grant, self.grant_identity),
            (self.database, self.database_identity),
        ):
            if identity is None:
                continue
            try:
                current = path.lstat()
            except FileNotFoundError:
                continue
            if (current.st_dev, current.st_ino) != identity:
                raise WorkbenchUnavailableError(
                    "Generation cleanup identity changed"
                )
            path.unlink()
        return status


class QueryOwner:
    def __init__(self, producer, binding):
        self.producer = producer
        self.binding = binding
        self.router = None
        self.generations = []

    def refresh(self):
        generation = QueryGeneration(self.producer, self.binding)
        try:
            generation.ready()
            if self.router is None:
                self.router = GenerationRouter(generation.scope)
            self.router.activate(generation)
        except BaseException:
            generation.close()
            raise
        self.generations.append(generation)
        self.producer._query_router = self.router
        self.producer._query_process = generation.process
        self._retire()

    def close(self):
        self.producer._query_router = None
        self.producer._query_process = None
        self.producer._query_owner = None
        failure = None
        for generation in reversed(self.generations):
            try:
                generation.close()
            except (OSError, RuntimeError) as error:
                if failure is None:
                    failure = error
        if failure is not None:
            raise failure

    def result_control(self, query_id, operation):
        self.router.result_control(query_id, operation)
        if operation == "drop":
            self._retire()

    @contextmanager
    def lifecycle_generation(self):
        try:
            with self.router.active_lease() as generation:
                yield generation
        finally:
            self._retire()

    def _retire(self):
        for generation in self.router.take_retired():
            try:
                generation.close()
                self.generations.remove(generation)
            except (OSError, RuntimeError) as error:
                self.producer.mark_source_coverage_failed()
                raise WorkbenchUnavailableError(
                    "Retired generation settlement is unknown"
                ) from error


@contextmanager
def selected_generation(producer, binding):
    owner = QueryOwner(producer, binding)
    try:
        owner.refresh()
        producer._query_owner = owner
        producer._query_launch_id = str(uuid4())
        yield
    finally:
        owner.close()
