"""Run the native C213 → C214 → C215 handoff after a settled Atom publication."""

from dataclasses import dataclass, replace
from pathlib import Path

from ..PROCESSORS_C204.ARCHITECTURE_C215.regular_formal_spec import (
    FormalSpecCommit,
    FormalSpecStore,
    publish_formal_spec,
)
from ..PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations import (
    ProjectionBinding,
    ProjectionCommit,
    ProjectionJob,
)
from ..PROCESSORS_C204.PROJECT_MODEL_C213.regular_model import (
    ModelCommit,
    ModelStore,
    publish_model,
)
from ..PROCESSORS_C204.PROJECT_STRUCTURE_C214.regular_structure import (
    StructureCommit,
    StructureStore,
    publish_structure,
)


@dataclass(frozen=True)
class CanonRebuild:
    projection: ProjectionCommit
    model: ModelCommit
    structure: StructureCommit
    architecture: FormalSpecCommit


@dataclass(frozen=True)
class CanonStores:
    model: ModelStore
    structure: StructureStore
    architecture: FormalSpecStore

    def verify(self, binding: ProjectionBinding):
        attrs = ('project', 'runtime', 'instance_id', 'database', 'storage_id')
        target = binding.read_context.target
        server = binding.writer_adapter._server_instance
        for store in (self.model, self.structure, self.architecture):
            store.verify()
            adapter = store.ro if isinstance(store, FormalSpecStore) else store.reader_adapter
            if (adapter._server_instance != server or store.read.target != target
                    or any(getattr(store.reader, key) != getattr(binding.writer, key) for key in attrs)):
                raise ValueError('Canon owners must use the same admitted native Project as C217')


def rebuild_canon(stores: CanonStores, binding: ProjectionBinding, projection: ProjectionCommit,
                  invocation: str, blueprint: Path, lean: Path, compiler, *,
                  canonical_imports: tuple[Path, Path] | None = None) -> CanonRebuild:
    """Use the Runtime-held settled publication; never infer or replay a builder commit."""
    binding.verify(projection.staged)
    receipt, job = projection.database_commit, projection.job
    if (projection.generation != f'{job.job_id}/atoms' or receipt.connection_id != binding.writer.connection_id
            or receipt.transaction_id != f'{job.job_id}/projection' or not receipt.commit_id.strip()):
        raise ValueError('Canon requires the settled C217 publication on this Project')
    stores.verify(binding)
    model = publish_model(stores.model, invocation, job.model_basis, blueprint, lean,
                          canonical_imports=canonical_imports)
    structure = publish_structure(stores.structure, invocation, model.basis)
    architecture = publish_formal_spec(stores.architecture, invocation, structure, compiler)
    return CanonRebuild(projection, model, structure, architecture)


def canon_refresh(binding: ProjectionBinding, result: CanonRebuild, invocation: str
                  ) -> tuple[ProjectionBinding, ProjectionJob]:
    """Prepare the distinct post-build C217 transaction without advancing C211."""
    prior, model, structure, architecture = result.projection, result.model, result.structure, result.architecture
    commits = (model.commit_id, structure.commit_id, architecture.commit_id)
    if (not all(commits) or len(set(commits)) != 3 or prior.staged != binding.confirmed_foreground
            or not model.basis == structure.model_basis == architecture.model_basis
            or structure.structure_basis != architecture.structure_basis):
        raise ValueError('Canon refresh requires a complete settled rebuild of the retained publication')
    refreshed = replace(binding, prior_publication=prior, canon_model_commit=model)
    job = replace(prior.job, job_id=f'{invocation}-canon-refresh', model_basis=model.basis)
    return refreshed, job
