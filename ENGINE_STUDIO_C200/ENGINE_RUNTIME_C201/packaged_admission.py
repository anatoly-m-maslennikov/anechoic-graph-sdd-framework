"""Bind packaged startup to a fresh private C202 database and installed Canon."""

import json
import os
from pathlib import Path
from tempfile import mkdtemp
from uuid import uuid4

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    BatchAdmissionContext,
)
from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.read_only.read_only__shared import (
    BoundReadAdapter,
)

from ..API_BACKEND_C206.IWE_CONSOLE_SERVICES_C221.query_run__shared import (
    QueryPort,
)
from ..LIBRARIES.schema_setup.schema_setup__shared import (
    OwnerCatalog,
    OwnerSetup,
    prepare_owned_schema,
)
from ..PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
    ProjectionJob,
)
from ..PROCESSORS_C204.PROJECT_STRUCTURE_C214.regular_structure import (
    StructureStore,
    publish_structure,
)
from ..SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic__shared import (
    Scope,
)
from ..TOOLS_C205.ATOM_REVISION_LIFECYCLE_TOOLS_C218.decision_basis import (
    DecisionBasis,
)
from ..TOOLS_C205.ATOM_REVISION_LIFECYCLE_TOOLS_C218.decision_files__shared import (
    DecisionFiles,
)
from ._live_admission import LiveProjectAdmission
from .foreground_projection import ProjectingRuntime, ProjectionStartup
from .project_discovery import ProjectSelection
from .startup_grants import OwnerGrants, StartupGrants, issue_startup_grants
from .tool_dispatch_http import ProjectToolPorts


def install_schema(adapter, writer, grant, catalog, invocation):
    receipt = prepare_owned_schema(
        OwnerSetup(adapter, writer, grant, catalog, catalog.basis), invocation
    )
    if (
        receipt.writer != writer
        or receipt.owner != catalog.owner
        or receipt.basis != catalog.basis
        or receipt.tables != catalog.tables
        or receipt.views != catalog.views
        or receipt.transaction_id != f"{invocation}/schema"
        or not receipt.commit_id
    ):
        raise RuntimeError("Expected a confirmed owner schema receipt")
    return receipt


def require_batch(grant) -> BatchAdmissionContext:
    if not isinstance(grant, BatchAdmissionContext):
        raise TypeError("Expected a separately scoped startup batch grant")
    return grant


def open_schema(adapter_for, issued: OwnerGrants, catalog, invocation):
    setup = require_batch(issued.statements[0])
    adapter = adapter_for(issued.opening)
    writer = adapter.open_write(f"{invocation}/open")
    install_schema(adapter, writer, setup, catalog, invocation)
    return adapter, writer


class PackagedProject(ProjectingRuntime):
    def __init__(
        self, admission, projection, selected, structure, grants, query
    ):
        super().__init__(admission, projection)
        self._selection = selected
        self._structure = structure
        self._tool_grants = grants
        self._query_grants = query

    def bind_lifecycle(self):
        if self._structure is None or self._tool_grants is None:
            return None
        with self._lifecycle:
            publication = self.readiness
            if publication is None:
                raise RuntimeError(
                    "C218 startup requires the committed foreground publication"
                )
            invocation = f"{uuid4().hex}/C214"
            write, read, author = self._tool_grants
            adapter, writer = open_schema(
                self._adapter, write, self._structure, invocation
            )
            reader_adapter = self._adapter(read.opening)
            reader = reader_adapter.open_read(f"{invocation}/read")
            store = StructureStore(
                reader_adapter,
                reader,
                read.statements[0],
                adapter,
                writer,
                require_batch(write.statements[1]),
            )
            receipt = publish_structure(
                store, invocation, publication.job.model_basis
            )
            if (
                receipt.writer != writer
                or receipt.server_instance != self.admission.server_instance
                or receipt.model_basis != publication.job.model_basis
                or not receipt.structure_basis
                or receipt.transaction != f"{invocation}/structure"
                or not receipt.commit_id
                or self.readiness != publication
            ):
                raise RuntimeError(
                    "Expected a C214 commit for the held foreground publication"
                )
            native = self._adapter(author.opening)
            author_handle = native.open_read(f"{invocation}/C218")
            basis = DecisionBasis(
                self,
                native,
                author_handle,
                author.statements[0],
                self.committed_model_image,
            )
            basis.verify()
            lifecycle = DecisionFiles(self._selection, basis)
            query = self._query_grants
            if query is None:
                raise RuntimeError("Expected the packaged query reader grant")
            query_adapter = self._adapter(query.opening)
            query_handle = query_adapter.open_read(f"{invocation}/C221")
            (read_query,) = query.statements
            query_reader = BoundReadAdapter(
                query_adapter, query_handle, read_query
            )

            return ProjectToolPorts(lifecycle, QueryPort(self, query_reader.read))


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class InstalledStartup:
    binary: Path
    image: InstanceOf[ImageBasis]
    loader: InstanceOf[OwnerCatalog]
    projector: InstanceOf[OwnerCatalog]
    model: InstanceOf[OwnerCatalog]
    structure: InstanceOf[OwnerCatalog] | None = None

    def bootstrap(
        self, adapter_for, issued: StartupGrants, invocation, verified
    ):
        verified.recheck(self.image)
        templates = verified.document["templates"]
        if not templates or len({row["id"] for row in templates}) != len(
            templates
        ):
            raise ValueError(
                "Expected a nonempty, unique installed Template catalog"
            )
        adapter, writer = open_schema(
            adapter_for, issued.model, self.model, f"{invocation}/C213"
        )
        statements = [
            (
                "INSERT INTO canon.mrt_model (basis, model) VALUES (?, ?::JSON)",
                [
                    verified.basis,
                    json.dumps(verified.document, ensure_ascii=False),
                ],
            )
        ]
        statements.extend(
            (
                "INSERT INTO canon.mrt_resolved_templates (id, basis, template) VALUES (?, ?, ?::JSON)",
                [
                    row["id"],
                    verified.basis,
                    json.dumps(row, ensure_ascii=False),
                ],
            )
            for row in templates
        )
        transaction = f"{invocation}/bootstrap"
        grant = require_batch(issued.model.statements[1])
        reply = adapter.write_sql(
            writer,
            transaction,
            transaction,
            statements=statements,
            batch_context=grant,
        )["outcome"]
        if (
            reply["transaction_id"] != transaction
            or reply["connection_id"] != writer.connection_id
            or not reply["commit_id"]
        ):
            raise RuntimeError("Expected a confirmed C213 bootstrap commit")

    def admit(
        self, selected: ProjectSelection, run_dir: Path
    ) -> ProjectingRuntime:
        verified = self.image.verify()
        private = Path(mkdtemp(prefix="p-", dir=run_dir))
        database, socket = private / "project.duckdb", private / "db.sock"
        scope = Scope(selected.prefix, "studio", str(uuid4()))
        issued = issue_startup_grants(
            private, database, scope, lifecycle=self.structure is not None
        )
        setup = require_batch(issued.loader.statements[0])
        statement = issued.loader.statements[1]
        batch = require_batch(issued.loader.statements[2])
        publish = require_batch(issued.projection_write.statements[1])

        def catalog(loader_adapter, loader_writer, mode, invocation):
            if mode != "fresh":
                raise ValueError(
                    "Packaged startup currently admits only a fresh database"
                )
            receipt = install_schema(
                loader_adapter, loader_writer, setup, self.loader, invocation
            )
            open_schema(
                owner._adapter,
                issued.projection_write,
                self.projector,
                f"{invocation}/C217",
            )
            self.bootstrap(owner._adapter, issued, invocation, verified)
            return receipt

        admission = LiveProjectAdmission(
            selected.root,
            selected.control,
            database,
            scope,
            self.binary,
            socket,
            issued.file,
            issued.server_instance,
            issued.runtime_token,
            issued.adapter_bearer,
            issued.create,
            issued.loader.opening,
            statement,
            batch,
            catalog,
            dict(os.environ),
            self.loader.basis,
            project_declaration=selected.declaration,
        )
        job = ProjectionJob(
            "foreground", "declared-project", "packaged-studio", verified.basis
        )
        projection = ProjectionStartup(
            job,
            self.image,
            issued.projection_read.opening,
            issued.projection_write.opening,
            issued.projection_read.statements[0],
            publish,
            selected.identity,
        )
        owner = PackagedProject(
            admission,
            projection,
            selected,
            self.structure,
            issued.lifecycle,
            issued.query,
        )
        return owner
