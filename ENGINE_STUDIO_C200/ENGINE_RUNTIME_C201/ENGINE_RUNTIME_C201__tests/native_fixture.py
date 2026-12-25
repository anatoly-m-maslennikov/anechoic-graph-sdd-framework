"""Disposable C202 server and genuinely issued C211 C209 grants for Runtime tests."""

import json
import os
import secrets
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from uuid import uuid4

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
    C209Adapter,
)

from ...LIBRARIES.schema_setup.declarations import owner_catalog
from ...LIBRARIES.schema_setup.schema_setup__shared import (
    OwnerSetup,
    prepare_owned_schema,
)
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.ANECHOIC_LOADER_C211__tests.c211_process import (
    DropRelay,
)
from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import (
    Scope,
)
from .._live_admission import _AdapterCredential

ATOM_ROOT = (
    Path(__file__).resolve().parents[3]
    / "_anechoic_anechoic"
    / ("ENGINE_STUDIO_C200")
)


def owned_loader_catalog():
    return owner_catalog(ATOM_ROOT, "C211")


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class Grants:
    create: AdmissionContext
    writer: AdmissionContext
    reader: AdmissionContext
    loader_setup: BatchAdmissionContext
    read: AdmissionContext
    statement: AdmissionContext
    batch: BatchAdmissionContext


def contexts(scope):
    def make(operation, authority, component="C211"):
        return AdmissionContext(
            scope.project,
            scope.runtime,
            scope.instance_id,
            "project",
            "storage",
            "project-db",
            operation,
            authority,
            original_component=component,
        )

    return Grants(
        make("provision_database", "create", "C201"),
        make("open_write", "writer"),
        make("open_read", "reader"),
        BatchAdmissionContext(**vars(make("prepare_schema", "loader-setup"))),
        make("read_sql", "read"),
        make("load_anechoic", "statement"),
        BatchAdmissionContext(**vars(make("load_anechoic", "batch"))),
    )


def write_grants(path, grants, database, server_instance, bearer):
    def grant(ctx, mode=None, *, opening=None):
        row = {**vars(ctx), "caller": "C209", "bearer": bearer}
        if mode:
            row["mode"] = mode
        if opening:
            row["open_authority_ref"] = opening.authority_ref
        else:
            row["path"] = str(database)
        if isinstance(ctx, BatchAdmissionContext):
            row["internal_batch"] = True
        return row

    config = {
        "server_instance": server_instance,
        "create_database": [grant(grants.create)],
        "open_database": [
            grant(grants.writer, "RW"),
            grant(grants.reader, "RO"),
        ],
        "execute_query": [
            grant(grants.loader_setup, "RW", opening=grants.writer),
            grant(grants.read, "RO", opening=grants.reader),
            grant(grants.statement, "RW", opening=grants.writer),
            grant(grants.batch, "RW", opening=grants.writer),
        ],
    }
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        json.dump(config, stream)


def prepare_catalog(adapter, grants):
    adapter(grants.create).provision_database("create")
    loader = adapter(grants.writer)
    handle = loader.open_write("loader-setup-writer")
    catalog = owned_loader_catalog()
    return prepare_owned_schema(
        OwnerSetup(
            loader, handle, grants.loader_setup, catalog, catalog.basis
        ),
        "schema-fixture",
    )


@contextmanager
def drop_relay(path, upstream, invocation):
    relay = DropRelay(path, upstream, invocation)
    thread = Thread(
        target=relay.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
    )
    thread.start()
    try:
        yield relay
    finally:
        relay.shutdown()
        relay.server_close()
        thread.join(timeout=8)


@contextmanager
def native_project(binary):
    with TemporaryDirectory(prefix="c201-", dir="/tmp") as name:
        root = Path(name).resolve()
        sock, grant_path = root / "serve.sock", root / "grants.json"
        scope = Scope("runtime-test", "staging-test", str(uuid4()))
        grants, server_instance, bearer = (
            contexts(scope),
            str(uuid4()),
            secrets.token_urlsafe(32),
        )
        write_grants(
            grant_path,
            grants,
            root / "project.duckdb",
            server_instance,
            bearer,
        )

        def adapter(context, endpoint=sock):
            credential = _AdapterCredential(
                socket_path=endpoint,
                instance_id=scope.instance_id,
                component="C209",
                token=bearer,
                operations=(
                    "create_database",
                    "open_database",
                    "execute_query",
                    "execute_query_batch",
                ),
            )
            return C209Adapter(
                endpoint,
                context,
                credential=credential,
                server_instance=server_instance,
            )

        env = {
            **os.environ,
            "ANECHOIC_C202_RUNTIME_TOKEN": secrets.token_urlsafe(32),
        }
        with subprocess.Popen(
            [binary, "--c202", sock, grant_path], cwd=root, env=env
        ) as process:
            try:
                deadline = time.monotonic() + 8
                while not sock.exists():
                    if (
                        process.poll() is not None
                        or time.monotonic() > deadline
                    ):
                        raise RuntimeError(
                            f"Native server did not start: {process.poll()}"
                        )
                    time.sleep(0.03)
                prepare_catalog(adapter, grants)
                yield root, scope, sock, grants, adapter
            finally:
                process.terminate()
                try:
                    process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=8)
