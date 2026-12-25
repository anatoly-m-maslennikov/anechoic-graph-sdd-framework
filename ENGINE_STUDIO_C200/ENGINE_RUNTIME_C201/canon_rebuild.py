"""Run the native C213 → C214 → C215 handoff after a settled Atom publication."""

from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from typing import Annotated

from pydantic import ConfigDict, InstanceOf, WrapValidator
from pydantic.dataclasses import dataclass

from ..PROCESSORS_C204.ARCHITECTURE_C215.regular_formal_spec import (
    FormalSpecCommit,
    FormalSpecStore,
    publish_formal_spec,
)
from ..PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
    ProjectionBinding,
    ProjectionCommit,
    ProjectionReply,
    publish_atoms_and_relations,
)
from ..PROCESSORS_C204.PROJECT_MODEL_C213.lean_engine.project_declarations import (
    SourceRevision,
)
from ..PROCESSORS_C204.PROJECT_MODEL_C213.regular_model import (
    ModelCommit,
    ModelStore,
    publish_model,
)
from ..PROCESSORS_C204.PROJECT_MODEL_C213.regular_project_model import (
    publish_project_model,
)
from ..PROCESSORS_C204.PROJECT_STRUCTURE_C214.regular_structure import (
    StructureCommit,
    StructureStore,
    publish_structure,
)

_RECORD = ConfigDict(strict=True, extra="forbid", arbitrary_types_allowed=True)


def _retain_modules(value, validate):
    """Validate the module entries but keep the caller's mapping holder."""
    validate(value)
    return value


@dataclass(frozen=True, config=_RECORD)
class CanonRebuild:
    projection: InstanceOf[ProjectionCommit]
    refresh: InstanceOf[ProjectionReply]
    model: ModelCommit
    structure: StructureCommit
    architecture: FormalSpecCommit
    image: InstanceOf[ImageBasis]


@dataclass(frozen=True, config=_RECORD)
class ProjectConfigBuild:
    canonical: InstanceOf[ImageBasis]
    modules: Annotated[
        Mapping[SourceRevision, str], WrapValidator(_retain_modules)
    ]
    destination: Path


@dataclass(frozen=True, config=_RECORD)
class CanonStores:
    model: ModelStore
    structure: StructureStore
    architecture: FormalSpecStore

    def verify(self, binding: ProjectionBinding):
        attrs = ("project", "runtime", "instance_id", "database", "storage_id")
        target = binding.read_context.target
        server = binding.writer_adapter._server_instance
        for store in (self.model, self.structure, self.architecture):
            store.verify()
            adapter = (
                store.ro
                if isinstance(store, FormalSpecStore)
                else store.reader_adapter
            )
            if (
                adapter._server_instance != server
                or store.read.target != target
                or any(
                    getattr(store.reader, key) != getattr(binding.writer, key)
                    for key in attrs
                )
            ):
                raise ValueError(
                    "Canon owners must use the same admitted native Project as C217"
                )


class CanonRefreshError(RuntimeError):
    def __init__(self, model: ModelCommit, job, reply: ProjectionReply):
        super().__init__(reply.error or "Uncorrelated Canon refresh reply")
        self.model = model
        self.job = job
        self.reply = reply
        self.is_unknown = reply.is_unknown or reply.result is not None


def rebuild_canon(
    stores: CanonStores,
    binding: ProjectionBinding,
    projection: ProjectionCommit,
    invocation: str,
    blueprint: Path,
    image: ImageBasis,
    compiler,
    *,
    canonical_imports: tuple[Path, Path] | None = None,
    project_config: ProjectConfigBuild | None = None,
) -> CanonRebuild:
    """Use the Runtime-held settled publication; never infer or replay a builder commit."""
    binding.verify(projection.staged)
    receipt, job = projection.database_commit, projection.job
    if (
        projection.generation != f"{job.job_id}/atoms"
        or receipt.connection_id != binding.writer.connection_id
        or receipt.transaction_id != f"{job.job_id}/projection"
        or not receipt.commit_id.strip()
    ):
        raise ValueError(
            "Canon requires the settled C217 publication on this Project"
        )
    stores.verify(binding)
    if project_config is None:
        model = publish_model(
            stores.model,
            invocation,
            job.model_basis,
            blueprint,
            image.lean,
            canonical_imports=canonical_imports,
        )
    else:
        canonical = project_config.canonical
        if (
            canonical.effective_project_model
            or canonical.lean != image.lean
            or canonical_imports is not None
        ):
            raise ValueError(
                "Project Config build requires the admitted Canonical package and one explicit mode"
            )
        model, package = publish_project_model(
            stores.model,
            binding,
            projection,
            invocation,
            image.lean,
            canonical.model,
            canonical.package,
            project_config.modules,
            project_config.destination,
        )
        image = replace(
            image,
            model=package.model,
            package=package.package,
            effective_project_model=True,
        )
    refreshed = replace(
        binding, prior_publication=projection, canon_model_commit=model
    )
    next_job = replace(
        job, job_id=f"{invocation}-canon-refresh", model_basis=model.basis
    )
    refresh = publish_atoms_and_relations(
        refreshed, next_job, projection.staged, image
    )
    result = refresh.result
    if (
        result is None
        or result.job != next_job
        or result.staged != projection.staged
        or result.generation != f"{next_job.job_id}/atoms"
        or result.database_commit.connection_id != binding.writer.connection_id
        or result.database_commit.transaction_id
        != f"{next_job.job_id}/projection"
        or not result.database_commit.commit_id.strip()
    ):
        raise CanonRefreshError(model, next_job, refresh)
    structure = publish_structure(stores.structure, invocation, model.basis)
    architecture = publish_formal_spec(
        stores.architecture, invocation, structure, compiler
    )
    return CanonRebuild(
        projection, refresh, model, structure, architecture, image
    )
