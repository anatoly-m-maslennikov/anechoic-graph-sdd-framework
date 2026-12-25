"""Disposable native C202/C209 project for C217 projection integration tests.

``native_projection_project(binary, model_path)`` yields
``(root: Path, scope: Scope, socket_path: Path, grants: Grants,
  adapter: Callable[[AdmissionContext, Path | None], C209Adapter])``.
The adapter's optional second argument replaces the socket endpoint (e.g. a
DropRelay); all grants still address the same native database and scope.
The fixture installs only prerequisite DDL, not C217's published atom tables
or hash view. The Model basis is SHA-256 of the exact verified-image bytes.
"""

import hashlib
import json
import os
import secrets
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
    C209Adapter,
)

from ....LIBRARIES.schema_setup.declarations import owner_catalog
from ....LIBRARIES.schema_setup.schema_setup__shared import (
    OwnerSetup,
    prepare_owned_schema,
)
from ....SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import (
    Scope,
)

SPEC = (
    Path(__file__).resolve().parents[4]
    / "_anechoic_anechoic"
    / ("ENGINE_STUDIO_C200/PROCESSORS_C204")
)


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class Grants:
    create: InstanceOf[AdmissionContext]
    loader_setup: InstanceOf[BatchAdmissionContext]
    projection_setup: InstanceOf[BatchAdmissionContext]
    model_writer: InstanceOf[AdmissionContext]
    model_setup: InstanceOf[BatchAdmissionContext]
    bootstrap: InstanceOf[BatchAdmissionContext]
    writer: InstanceOf[AdmissionContext]
    reader: InstanceOf[AdmissionContext]
    read: InstanceOf[AdmissionContext]
    statement: InstanceOf[AdmissionContext]
    batch: InstanceOf[BatchAdmissionContext]
    projection_ro: InstanceOf[AdmissionContext]
    projection_rw: InstanceOf[AdmissionContext]
    projection_read: InstanceOf[AdmissionContext]
    projection_publish: InstanceOf[AdmissionContext]
    projection_batch: InstanceOf[BatchAdmissionContext]


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class _Credential:
    socket_path: InstanceOf[Path]
    instance_id: str
    component: str
    token: str
    operations: tuple[str, ...]


type _GrantRow = dict[str, str | bool]


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class _GrantFile:
    server_instance: str
    create_database: list[_GrantRow]
    open_database: list[_GrantRow]
    execute_query: list[_GrantRow]


def contexts(scope):
    def make(component, operation, authority):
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
        make("C201", "provision_database", "create"),
        BatchAdmissionContext(
            **vars(make("C211", "prepare_schema", "loader-setup"))
        ),
        BatchAdmissionContext(
            **vars(make("C217", "prepare_schema", "projection-setup"))
        ),
        make("C213", "open_write", "model-writer"),
        BatchAdmissionContext(
            **vars(make("C213", "prepare_schema", "model-setup"))
        ),
        BatchAdmissionContext(
            **vars(make("C213", "bootstrap_model", "bootstrap"))
        ),
        make("C211", "open_write", "loader-writer"),
        make("C211", "open_read", "loader-reader"),
        make("C211", "read_sql", "loader-read"),
        make("C211", "load_anechoic", "loader-statement"),
        BatchAdmissionContext(
            **vars(make("C211", "load_anechoic", "loader-batch"))
        ),
        make("C217", "open_read", "projection-reader"),
        make("C217", "open_write", "projection-writer"),
        make("C217", "read_sql", "projection-read"),
        make("C217", "publish_atoms_and_relations", "projection-statement"),
        BatchAdmissionContext(
            **vars(
                make("C217", "publish_atoms_and_relations", "projection-batch")
            )
        ),
    )


def write_grants(path, grants, database, server_instance, bearer, *, extra=()):
    def grant(context, mode=None, *, opening=None):
        row = {**vars(context), "caller": "C209", "bearer": bearer}
        if mode is not None:
            row["mode"] = mode
        if opening is None:
            row["path"] = str(database)
        else:
            row["open_authority_ref"] = opening.authority_ref
        if isinstance(context, BatchAdmissionContext):
            row["internal_batch"] = True
        return row

    extra = tuple(extra)
    config = _GrantFile(
        server_instance=server_instance,
        create_database=[grant(grants.create)],
        open_database=[
            grant(grants.model_writer, "RW"),
            grant(grants.writer, "RW"),
            grant(grants.reader, "RO"),
            grant(grants.projection_ro, "RO"),
            grant(grants.projection_rw, "RW"),
            *(grant(opening, mode) for opening, mode, _ in extra),
        ],
        execute_query=[
            grant(grants.loader_setup, "RW", opening=grants.writer),
            grant(grants.projection_setup, "RW", opening=grants.projection_rw),
            grant(grants.model_setup, "RW", opening=grants.model_writer),
            grant(grants.bootstrap, "RW", opening=grants.model_writer),
            grant(grants.read, "RO", opening=grants.reader),
            grant(grants.statement, "RW", opening=grants.writer),
            grant(grants.batch, "RW", opening=grants.writer),
            grant(grants.projection_read, "RO", opening=grants.projection_ro),
            grant(
                grants.projection_publish, "RW", opening=grants.projection_rw
            ),
            grant(grants.projection_batch, "RW", opening=grants.projection_rw),
            *(
                grant(context, mode, opening=opening)
                for opening, mode, execute in extra
                for context in execute
            ),
        ],
    )
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as stream:
        json.dump(vars(config), stream)


def install_owner(adapter, connection, grant):
    catalog = owner_catalog(SPEC.parent, grant.original_component)
    owner = adapter(connection)
    handle = owner.open_write(grant.original_component + "-setup-writer")
    receipt = prepare_owned_schema(
        OwnerSetup(owner, handle, grant, catalog, catalog.basis),
        grant.original_component + "-setup",
    )
    assert receipt.owner == grant.original_component
    assert receipt.writer is handle
    return owner, handle


def install_model(adapter, grants, model_path):
    """Install the paired image data under C213; do not run a Model builder."""
    raw = Path(model_path).read_bytes()
    templates = json.loads(raw)["templates"]
    if (
        not isinstance(templates, list)
        or not templates
        or len({t["id"] for t in templates}) != len(templates)
    ):
        raise ValueError(
            "Verified-image Model requires a nonempty, unique Template roster"
        )
    basis = hashlib.sha256(raw).hexdigest()
    model, handle = install_owner(
        adapter, grants.model_writer, grants.model_setup
    )
    statements = [
        (
            "INSERT INTO canon.mrt_model (basis, model) VALUES (?, ?::JSON)",
            [basis, raw.decode()],
        )
    ]
    statements.extend(
        (
            "INSERT INTO canon.mrt_resolved_templates (id, basis, template) VALUES (?, ?, ?::JSON)",
            [row["id"], basis, json.dumps(row, ensure_ascii=False)],
        )
        for row in templates
    )
    model.write_sql(
        handle,
        "bootstrap",
        "bootstrap",
        statements=statements,
        batch_context=grants.bootstrap,
    )
    return basis


def prepare_catalog(adapter, grants, model_path):
    """Apply each Active DDL roster under its table writer's real C202 grant."""
    adapter(grants.create).provision_database("create")
    install_owner(adapter, grants.writer, grants.loader_setup)
    install_owner(adapter, grants.projection_rw, grants.projection_setup)
    install_model(adapter, grants, model_path)


@contextmanager
def native_projection_project(binary, model_path, *, extra_grants=None):
    """Yield (root, scope, socket_path, grants, adapter); see module docstring."""
    with TemporaryDirectory(prefix="c217-projection-", dir="/tmp") as name:
        root = Path(name).resolve()
        socket_path, grants_path = root / "serve.sock", root / "grants.json"
        scope = Scope("projection-test", "native-test", str(uuid4()))
        grants, server_instance, bearer = (
            contexts(scope),
            str(uuid4()),
            secrets.token_urlsafe(32),
        )
        extra = () if extra_grants is None else extra_grants(scope)
        write_grants(
            grants_path,
            grants,
            root / "project.duckdb",
            server_instance,
            bearer,
            extra=extra,
        )

        def adapter(context, endpoint=None):
            destination = socket_path if endpoint is None else Path(endpoint)
            credential = _Credential(
                socket_path=destination,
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
                destination,
                context,
                credential=credential,
                server_instance=server_instance,
            )

        env = {
            **os.environ,
            "ANECHOIC_C202_RUNTIME_TOKEN": secrets.token_urlsafe(32),
        }
        with subprocess.Popen(
            [str(binary), "--c202", str(socket_path), str(grants_path)],
            cwd=root,
            env=env,
        ) as process:
            try:
                deadline = time.monotonic() + 8
                while not socket_path.exists():
                    if (
                        process.poll() is not None
                        or time.monotonic() > deadline
                    ):
                        raise RuntimeError(
                            f"Native C202 did not start: {process.poll()}"
                        )
                    time.sleep(0.03)
                if model_path is None:
                    adapter(grants.create).provision_database("create")
                else:
                    prepare_catalog(adapter, grants, model_path)
                yield root, scope, socket_path, grants, adapter
            finally:
                process.terminate()
                try:
                    process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=8)
