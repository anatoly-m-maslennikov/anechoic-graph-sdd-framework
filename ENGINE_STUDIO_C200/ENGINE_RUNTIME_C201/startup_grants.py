"""Issue the fixed C202 authorities for one fresh C201 Project startup."""

import json
import os
from dataclasses import field
from pathlib import Path
from secrets import token_urlsafe
from uuid import uuid4

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
)

from ..SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic__shared import (
    Scope,
)
from ._staging_binding import canonical_directory, identifier


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class OwnerGrants:
    opening: AdmissionContext
    statements: tuple[AdmissionContext, ...]


@dataclass(
    frozen=True,
    config=ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True),
)
class StartupGrants:
    file: Path
    server_instance: str
    runtime_token: str = field(repr=False)
    adapter_bearer: str = field(repr=False)
    create: AdmissionContext
    loader: OwnerGrants
    model: OwnerGrants
    projection_write: OwnerGrants
    projection_read: OwnerGrants
    lifecycle: tuple[OwnerGrants, OwnerGrants, OwnerGrants] | None = None
    query: OwnerGrants | None = None


def issue_startup_grants(
    private: Path, database: Path, scope: Scope, *, lifecycle=False
) -> StartupGrants:
    """Bind new credentials and scoped operations to one absolute database path."""
    if (
        not canonical_directory(private)
        or private.stat().st_uid != os.getuid()
        or private.stat().st_mode & 0o077
        or not canonical_directory(database.parent)
        or database.exists()
        or database.is_symlink()
        or not database.name
        or type(scope) is not Scope
        or not all(identifier(value) for value in vars(scope).values())
    ):
        raise ValueError(
            "Grant issuance requires a private runtime directory and a fresh Project DB"
        )
    return _Issuer(private, database, scope).issue(lifecycle=lifecycle)


class _Issuer:
    def __init__(self, private, database, scope):
        self.path = private / "c202-grants.json"
        self.database = database
        self.scope = scope
        self.bearer = token_urlsafe(32)
        self.storage = str(uuid4())
        self.config = {
            "server_instance": str(uuid4()),
            "create_database": [],
            "open_database": [],
            "execute_query": [],
        }

    def context(self, component, operation, *, batch=False):
        kind = BatchAdmissionContext if batch else AdmissionContext
        return kind(
            self.scope.project,
            self.scope.runtime,
            self.scope.instance_id,
            "project",
            self.storage,
            "project-db",
            operation,
            f"{component}/{operation}/{'batch' if batch else 'single'}",
            original_component=component,
        )

    def row(self, context):
        return {**vars(context), "caller": "C209", "bearer": self.bearer}

    def owner(self, component, mode, operations):
        opening = self.context(
            component, "open_write" if mode == "RW" else "open_read"
        )
        self.config["open_database"].append(
            {**self.row(opening), "mode": mode, "path": str(self.database)}
        )
        statements = tuple(
            self.context(component, operation, batch=batch)
            for operation, batch in operations
        )
        self.config["execute_query"].extend(
            {
                **self.row(ctx),
                "mode": mode,
                "open_authority_ref": opening.authority_ref,
                **(
                    {"internal_batch": True}
                    if type(ctx) is BatchAdmissionContext
                    else {}
                ),
            }
            for ctx in statements
        )
        return OwnerGrants(opening, statements)

    def issue(self, *, lifecycle):
        create = self.context("C201", "provision_database")
        self.config["create_database"].append(
            {**self.row(create), "path": str(self.database)}
        )
        loader = self.owner(
            "C211",
            "RW",
            (
                ("prepare_schema", True),
                ("load_anechoic", False),
                ("load_anechoic", True),
            ),
        )
        model = self.owner(
            "C213", "RW", (("prepare_schema", True), ("bootstrap_model", True))
        )
        projection_write = self.owner(
            "C217",
            "RW",
            (("prepare_schema", True), ("publish_atoms_and_relations", True)),
        )
        projection_read = self.owner("C217", "RO", (("read_sql", False),))
        tools = query = None
        if lifecycle:
            tools = (
                self.owner(
                    "C214",
                    "RW",
                    (("prepare_schema", True), ("compileStructure", True)),
                ),
                self.owner("C214", "RO", (("read_sql", False),)),
                self.owner("C218", "RO", (("read_sql", False),)),
            )
            query = self.owner("C221", "RO", (("read_sql", False),))
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(self.config, stream)
        return StartupGrants(
            self.path,
            self.config["server_instance"],
            token_urlsafe(32),
            self.bearer,
            create,
            loader,
            model,
            projection_write,
            projection_read,
            tools,
            query,
        )
