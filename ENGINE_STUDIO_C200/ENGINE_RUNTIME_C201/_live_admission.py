"""Trusted, pre-issued Project/server selection for the private C201 owner."""

import json
from dataclasses import field
from pathlib import Path

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
)

from ..SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic__shared import (
    Scope,
)
from ._staging_binding import (
    canonical_directory,
    identifier,
    verify_project_declaration,
)

_PRIVATE_RECORD = ConfigDict(
    strict=True, extra="forbid", hide_input_in_errors=True
)


@dataclass(frozen=True, config=_PRIVATE_RECORD)
class _AdapterCredential:
    socket_path: Path
    instance_id: str
    component: str
    token: str = field(repr=False)
    operations: tuple[str, ...]


@dataclass(frozen=True, config=_PRIVATE_RECORD)
class LiveProjectAdmission:
    """Fixed Project and grants; catalog(adapter_for, mode) uses real C209."""

    project_root: Path
    control_root: Path
    database_path: Path
    scope: Scope
    binary: Path
    socket_path: Path
    grant_file: Path
    server_instance: str
    runtime_token: str = field(repr=False)
    c209_bearer: str = field(repr=False)
    create: AdmissionContext
    writer: AdmissionContext
    statement: AdmissionContext
    batch: BatchAdmissionContext
    catalog: object
    environment: InstanceOf[dict] = field(repr=False)
    catalog_basis: str
    project_declaration: Path | None = None

    def verify(self):
        roots = (
            self.project_root,
            self.control_root,
            self.socket_path.parent,
            self.database_path.parent,
        )
        if (
            not all(canonical_directory(root) for root in roots)
            or not self.control_root.is_relative_to(self.project_root)
            or not self.database_path.is_absolute()
            or self.database_path.name in ("", ".", "..")
            or self.database_path.is_symlink()
            or not self.socket_path.is_absolute()
            or self.socket_path.exists()
            or self.socket_path.is_symlink()
            or self.socket_path.parent == self.project_root
            or self.socket_path.parent.stat().st_mode & 0o077
            or not self.binary.is_file()
            or not self.binary.is_absolute()
            or not self.grant_file.is_file()
            or self.grant_file.is_symlink()
            or self.grant_file.stat().st_mode & 0o077
            or type(self.scope) is not Scope
            or not all(
                identifier(value)
                for value in (
                    self.scope.project,
                    self.scope.runtime,
                    self.scope.instance_id,
                )
            )
            or not identifier(self.server_instance)
            or not isinstance(self.runtime_token, str)
            or len(self.runtime_token) < 32
            or not all(
                c.isascii() and (c.isalnum() or c in "-_")
                for c in self.runtime_token
            )
            or not isinstance(self.c209_bearer, str)
            or len(self.c209_bearer) < 32
            or not callable(self.catalog)
            or not isinstance(self.environment, dict)
            or not isinstance(self.catalog_basis, str)
            or not self.catalog_basis.strip()
        ):
            raise ValueError(
                "Invalid admitted C201 Project or private server configuration"
            )
        verify_project_declaration(
            self.project_root, self.control_root, self.project_declaration
        )
        grants = (self.create, self.writer, self.statement, self.batch)
        if (
            type(self.create) is not AdmissionContext
            or type(self.writer) is not AdmissionContext
            or type(self.statement) is not AdmissionContext
            or type(self.batch) is not BatchAdmissionContext
            or any(
                (g.project, g.runtime, g.instance_id)
                != (
                    self.scope.project,
                    self.scope.runtime,
                    self.scope.instance_id,
                )
                for g in grants
            )
            or len({(g.database, g.storage_id, g.target) for g in grants}) != 1
            or (self.create.operation, self.create.original_component)
            != ("provision_database", "C201")
            or (self.writer.operation, self.writer.original_component)
            != ("open_write", "C211")
            or any(
                (g.operation, g.original_component)
                != ("load_anechoic", "C211")
                for g in (self.statement, self.batch)
            )
            or len({g.authority_ref for g in grants}) != len(grants)
        ):
            raise ValueError(
                "C201 admission grants have incompatible scope or authority"
            )
        config = json.loads(self.grant_file.read_text(encoding="utf-8"))
        if config.get("server_instance") != self.server_instance:
            raise ValueError("C202 instance differs from issued configuration")
        for grant, route, mode in (
            (self.create, "create_database", None),
            (self.writer, "open_database", "RW"),
            (self.statement, "execute_query", "RW"),
            (self.batch, "execute_query", "RW"),
        ):
            matches = [
                row
                for row in config.get(route, ())
                if isinstance(row, dict)
                and all(
                    row.get(key) == value for key, value in vars(grant).items()
                )
                and row.get("caller") == "C209"
                and row.get("bearer") == self.c209_bearer
                and (mode is None or row.get("mode") == mode)
            ]
            if len(matches) != 1 or (
                route == "execute_query"
                and not any(
                    row.get("open_authority_ref") == self.writer.authority_ref
                    and bool(row.get("internal_batch"))
                    is (grant is self.batch)
                    for row in matches
                )
            ):
                raise ValueError(
                    "Issued C202 grant does not match admitted C209 authority"
                )
            if route != "execute_query" and matches[0].get("path") != str(
                self.database_path
            ):
                raise ValueError(
                    "Issued C202 database path differs from selection"
                )
