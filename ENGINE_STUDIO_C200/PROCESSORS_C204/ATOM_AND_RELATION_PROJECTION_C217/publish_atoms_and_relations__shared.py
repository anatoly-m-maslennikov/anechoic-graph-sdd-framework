"""C217 EP28: initial native publication from one exact, retained C211 commit."""

import subprocess
from pathlib import Path

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    BatchAdmissionContext,
    C209Adapter,
    Connection,
    DatabaseCallError,
    DatabaseNotDispatched,
    DatabaseOutcomeUnknown,
    DatabaseUnavailable,
)

from ...SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import (
    CommitReceipt,
    Scope,
    StagingCommit,
)
from ..PROJECT_MODEL_C213.regular_model import ModelCommit
from ._catalog import CATALOG, PublishedLayout, layout_guard, observed_layout
from ._compiler import ImageBasis, compile_publication
from ._snapshot import read_snapshot


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ProjectionJob:
    job_id: str
    manifest: str
    bootstrap_version: str
    model_basis: str


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ProjectionCommit:
    job: ProjectionJob
    staged: StagingCommit
    generation: str
    database_commit: CommitReceipt
    layout: PublishedLayout | None = None


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ProjectionBinding:
    database_path: InstanceOf[Path]
    staging_adapter: InstanceOf[C209Adapter]
    staging_writer: InstanceOf[Connection]
    confirmed_foreground: StagingCommit
    reader_adapter: InstanceOf[C209Adapter]
    reader: InstanceOf[Connection]
    writer_adapter: InstanceOf[C209Adapter]
    writer: InstanceOf[Connection]
    read_context: InstanceOf[AdmissionContext]
    batch_context: InstanceOf[BatchAdmissionContext]
    fixture_component: str
    project_declaration: str | None = None
    prior_publication: ProjectionCommit | None = None
    canon_model_commit: ModelCommit | None = None

    def verify(self, staged):
        if staged != self.confirmed_foreground:
            raise ValueError(
                "Projection requires the owner-held foreground C211 receipt"
            )
        members = (
            (self.staging_adapter, self.staging_writer, "RW", "C211"),
            (self.reader_adapter, self.reader, "RO", "C217"),
            (self.writer_adapter, self.writer, "RW", "C217"),
        )
        request, receipt = staged.request, staged.database_commit
        if (
            self.project_declaration is not None
            and self.project_declaration not in request.covered_paths
        ):
            raise ValueError(
                "Project Declaration is not part of the confirmed staging coverage"
            )
        if (
            not self.database_path.is_absolute()
            or not self.fixture_component.strip()
        ):
            raise ValueError(
                "Projection requires the selected database and pinned Component"
            )
        server, storage = (
            self.writer_adapter._server_instance,
            (self.writer.database, self.writer.storage_id),
        )
        for adapter, connection, mode, owner in members:
            adapter._check_handle(connection, mode)
            if (
                connection.original_component != owner
                or adapter._server_instance != server
                or (connection.database, connection.storage_id) != storage
                or adapter._context.target
                != self.writer_adapter._context.target
                or Scope(
                    connection.project,
                    connection.runtime,
                    connection.instance_id,
                )
                != request.scope
            ):
                raise ValueError(
                    "Projection requires separately issued handles on the same scoped database"
                )
        if (
            len({connection.connection_id for _, connection, _, _ in members})
            != 3
            or receipt.connection_id != self.staging_writer.connection_id
            or receipt.transaction_id != f"{request.attempt_id}/stage"
            or not receipt.commit_id
            or len(staged.confirmed_effects) != 2
            or staged.confirmed_effects[1] != receipt
            or staged.confirmed_effects[0].connection_id
            != receipt.connection_id
            or staged.confirmed_effects[0].transaction_id
            != f"{request.attempt_id}/start"
            or not staged.confirmed_effects[0].commit_id
        ):
            raise ValueError(
                "Projection requires the exact foreground C211 receipt"
            )
        self.reader_adapter._execute_context(self.read_context)
        self.writer_adapter._execute_batch_context(self.batch_context)
        if (
            self.read_context.operation != "read_sql"
            or self.batch_context.operation != "publish_atoms_and_relations"
        ):
            raise ValueError(
                "Projection requires its separate read and internal publication grants"
            )


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ProjectionReply:
    result: ProjectionCommit | None = None
    error: str | None = None
    is_unknown: bool = False
    failed_statement: int | None = None

    def __post_init__(self):
        if (self.result is None) == (self.error is None) or (
            self.is_unknown and self.result is not None
        ):
            raise ValueError(
                "Projection reply must report one commit or failure"
            )


def follows_publication(binding, job, staged, prior):
    model = binding.canon_model_commit
    if model is None:
        request = staged.request
        return (
            job.model_basis == prior.job.model_basis
            and request.phase == "continuous"
            and request.previous_generation == prior.staged.request.generation
        )
    scope = ("project", "runtime", "instance_id", "database", "storage_id")
    return (
        staged == prior.staged
        and model.previous_basis == prior.job.model_basis
        and model.basis == job.model_basis
        and bool(model.commit_id.strip())
        and model.writer.original_component == "C213"
        and model.writer.mode == "RW"
        and model.server_instance == binding.writer_adapter._server_instance
        and model.transaction.endswith("/model")
        and all(
            getattr(model.writer, key) == getattr(binding.writer, key)
            for key in scope
        )
    )


def verify_generation(binding, job, staged):
    request, prior = staged.request, binding.prior_publication
    if prior is None:
        if (
            binding.canon_model_commit is not None
            or request.phase != "foreground"
            or request.previous_generation is not None
        ):
            raise ValueError(
                "Initial projection requires a foreground C211 receipt"
            )
        return
    commit = prior.database_commit
    same_project_inputs = (job.manifest, job.bootstrap_version) == (
        prior.job.manifest,
        prior.job.bootstrap_version,
    )
    if (
        not follows_publication(binding, job, staged, prior)
        or request.scope != prior.staged.request.scope
        or job.job_id == prior.job.job_id
        or not same_project_inputs
        or prior.generation != f"{prior.job.job_id}/atoms"
        or not commit.commit_id
        or commit.connection_id != binding.writer.connection_id
        or commit.transaction_id != f"{prior.job.job_id}/projection"
    ):
        raise ValueError(
            "Reconciliation requires the exact predecessor and an admitted Model basis transition"
        )


def _compile_args(binding, job, staged, snapshot):
    request, prior = staged.request, binding.prior_publication
    if prior is not None and prior.layout is None:
        raise ValueError(
            "Reconciliation requires the confirmed predecessor layout"
        )
    layout = prior.layout if prior else None
    return {
        **vars(request.scope),
        "database_path": str(binding.database_path),
        "server_instance": binding.writer_adapter._server_instance,
        "stage_connection": binding.staging_writer.connection_id,
        "stage_commit": staged.database_commit.commit_id,
        "attempt": request.attempt_id,
        "staged_generation": request.generation,
        "model_basis": job.model_basis,
        "manifest": job.manifest,
        "bootstrap_version": job.bootstrap_version,
        "job": job.job_id,
        "component_id": binding.fixture_component,
        "project_declaration_path": binding.project_declaration,
        "prior_definition": layout.definition if layout else None,
        "changed_basis": prior is not None
        and prior.job.model_basis != job.model_basis,
        **vars(snapshot),
    }


def _plan_publication(binding, job, staged, image):
    if not all(
        isinstance(value, str) and value.strip()
        for value in vars(job).values()
    ):
        raise ValueError("Missing projection job or bootstrap pin")
    if "/" in job.job_id or "\\" in job.job_id:
        raise ValueError("Invalid projection job ID")
    binding.verify(staged)
    verify_generation(binding, job, staged)
    verified = image.verify()
    if job.model_basis != verified.basis:
        raise ValueError(
            "Projection Model basis does not match the verified image"
        )
    model = binding.canon_model_commit
    if (
        model is not None
        and model.previous_basis != model.basis
        and model.package_receipt != verified.package_receipt
    ):
        raise ValueError(
            "Projection validator does not match the confirmed C213 package receipt"
        )
    snapshot = read_snapshot(binding, job, staged.request, verified)
    plan = compile_publication(
        image, _compile_args(binding, job, staged, snapshot)
    )
    verified.recheck(image)
    return plan


def publish_atoms_and_relations(
    binding: ProjectionBinding,
    job: ProjectionJob,
    staged: StagingCommit,
    image: ImageBasis,
) -> ProjectionReply:
    try:
        plan = _plan_publication(binding, job, staged, image)
    except subprocess.CalledProcessError as err:
        return ProjectionReply(
            error=err.stderr.strip()
            or "C213 validation or SQL lowering refused"
        )
    except (
        DatabaseCallError,
        DatabaseNotDispatched,
        DatabaseUnavailable,
        OSError,
        ValueError,
    ) as err:
        return ProjectionReply(error=str(err))
    transaction = f"{job.job_id}/projection"
    prior = binding.prior_publication
    statements = [
        layout_guard(prior.layout if prior else None),
        *((item["sql"], item["parameters"]) for item in plan["statements"]),
        (CATALOG, []),
    ]
    try:
        result = binding.writer_adapter.write_sql(
            binding.writer,
            transaction,
            transaction,
            statements=statements,
            batch_context=binding.batch_context,
        )
    except DatabaseOutcomeUnknown:
        return ProjectionReply(
            error="projection_outcome_unknown", is_unknown=True
        )
    except DatabaseCallError as err:
        return ProjectionReply(
            error=str(err),
            failed_statement=err.reply["error"].get("statement_index"),
        )
    except (DatabaseNotDispatched, ValueError) as err:
        return ProjectionReply(error=str(err))
    outcome = result["outcome"]
    receipt = CommitReceipt(
        outcome["connection_id"],
        outcome["transaction_id"],
        outcome["commit_id"],
    )
    try:
        layout = observed_layout(plan["definition"], result["results"][-1])
    except (KeyError, TypeError, ValueError) as err:
        return ProjectionReply(
            error=f"Cannot confirm C217 installed layout: {err}",
            is_unknown=True,
        )
    return ProjectionReply(
        result=ProjectionCommit(
            job, staged, plan["generation"], receipt, layout
        )
    )
