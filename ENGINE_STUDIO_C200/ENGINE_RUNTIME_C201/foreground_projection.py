"""Private C201 foreground readiness from a settled native C217 publication."""

from dataclasses import replace

from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209 import (
    BatchAdmissionContext,
)
from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209._c209 import (
    AdmissionContext,
    DatabaseCallError,
    DatabaseNotDispatched,
    DatabaseOutcomeUnknown,
    DatabaseUnavailable,
)

from ..PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations import (
    ImageBasis,
    ProjectionBinding,
    ProjectionJob,
    ProjectionReply,
    publish_atoms_and_relations,
)
from ..SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic import (
    PipelineReply,
    StagingCommit,
)
from .live_project_owner import LiveProjectOwner

_RECORD = ConfigDict(strict=True, extra="forbid", arbitrary_types_allowed=True)


@dataclass(frozen=True, config=_RECORD)
class ProjectionStartup:
    job: InstanceOf[ProjectionJob]
    image: InstanceOf[ImageBasis]
    read_open: AdmissionContext
    write_open: AdmissionContext
    read: AdmissionContext
    publish: BatchAdmissionContext
    fixture_component: str

    def verify(self, admission):
        selected = (self.read_open, self.write_open, self.read, self.publish)
        expected = (
            "open_read",
            "open_write",
            "read_sql",
            "publish_atoms_and_relations",
        )
        scope_keys = (
            "project",
            "runtime",
            "instance_id",
            "database",
            "storage_id",
            "target",
        )
        for context, operation in zip(selected, expected, strict=True):
            if (
                context.original_component != "C217"
                or context.operation != operation
                or any(
                    getattr(context, key) != getattr(admission.writer, key)
                    for key in scope_keys
                )
            ):
                raise ValueError("Foreign C217 scope or publication grant")
        if (
            type(self.publish) is not BatchAdmissionContext
            or any(type(ctx) is not AdmissionContext for ctx in selected[:3])
            or len({ctx.authority_ref for ctx in selected}) != len(selected)
        ):
            raise ValueError(
                "C217 requires separately issued read and publication authorities"
            )


@dataclass(frozen=True, config=_RECORD)
class ForegroundStart:
    staging_reply: PipelineReply
    projection_reply: InstanceOf[ProjectionReply] | None


def foreground_start_failure(
    step: ForegroundStart, *, ready: bool
) -> str | None:
    """Report the failed startup boundary without including nested error text."""
    staging = step.staging_reply
    if staging.error is not None:
        if staging.is_unknown:
            return "foreground staging settlement unknown"
        if staging.error.code in ("read_source", "invalid_capture"):
            return "foreground source capture failed"
        return "foreground staging did not commit"
    projection = step.projection_reply
    if projection is None:
        return "foreground projection receipt missing"
    if projection.is_unknown:
        return "foreground projection settlement unknown"
    if projection.result is None:
        return "foreground projection did not commit"
    return None if ready else "foreground readiness unavailable"


class ForegroundProjectionError(RuntimeError):
    """A staging commit settled but did not yield a confirmed publication."""

    def __init__(self, step: ForegroundStart):
        self.step = step
        projection = step.projection_reply
        self.is_unknown = projection is not None and projection.is_unknown
        super().__init__(
            projection.error
            if projection is not None
            else "Missing foreground projection reply"
        )


def require_projected_staging(step: ForegroundStart) -> PipelineReply:
    if step.staging_reply.result is not None:
        projection = step.projection_reply
        if projection is None or projection.result is None:
            raise ForegroundProjectionError(step)
    return step.staging_reply


def correlates(binding, job, staged, reply):
    if reply.is_unknown or reply.error is not None or reply.result is None:
        return False
    result = reply.result
    commit = result.database_commit
    return (
        result.job == job
        and result.staged == staged == binding.confirmed_foreground
        and result.generation == f"{job.job_id}/atoms"
        and commit.connection_id == binding.writer.connection_id
        and commit.transaction_id == f"{job.job_id}/projection"
        and bool(commit.commit_id.strip())
    )


class ProjectingRuntime(LiveProjectOwner):
    """One disposable startup; no retry, inferred Ready, or recovered publication."""

    def __init__(
        self, admission, projection: ProjectionStartup, *, watcher_factory=None
    ):
        projection.verify(admission)
        super().__init__(admission, watcher_factory=watcher_factory)
        self._projection = projection
        self._canonical_image = projection.image
        self._foreground: StagingCommit | None = None
        self._reserved_projection: ProjectionJob | None = None
        self._ready = None
        self._published_binding: ProjectionBinding | None = None

    @property
    def readiness(self):
        with self._lifecycle:
            if (
                self._stopped
                or self.process is None
                or self.process.poll() is not None
            ):
                return None
            return self._ready

    @property
    def committed_model_image(self):
        with self._lifecycle:
            if self.readiness is None:
                raise ValueError("Project has no Ready Model package")
            return self._projection.image

    @property
    def reserved_projection(self):
        with self._lifecycle:
            return self._reserved_projection

    def start(self, mode, attempt_id, generation):
        step = self.start_with_projection(mode, attempt_id, generation)
        return require_projected_staging(step)

    def start_with_projection(
        self, mode, attempt_id, generation
    ) -> ForegroundStart:
        with self._lifecycle:
            if mode != "fresh":
                raise ValueError(
                    "Foreground projection requires a fresh disposable Project DB"
                )
            stage = super().start(mode, attempt_id, generation)
            if stage.result is None:
                return ForegroundStart(stage, None)
            self._foreground = stage.result
            projection = self._publish_foreground()
            return ForegroundStart(stage, projection)

    def _open_projection(self, staged):
        config = self._projection
        ro, rw = (
            self._adapter(config.read_open),
            self._adapter(config.write_open),
        )
        reader = ro.open_read(f"{config.job.job_id}/open-ro")
        writer = rw.open_write(f"{config.job.job_id}/open-rw")
        staging = self.staging
        if staging is None:
            raise ValueError(
                "Projection requires the Runtime-owned staging admission"
            )
        stage = staging._binding
        return ProjectionBinding(
            self.admission.database_path,
            stage.adapter,
            stage.writer,
            staged,
            ro,
            reader,
            rw,
            writer,
            config.read,
            config.publish,
            config.fixture_component,
            project_declaration=staging.admission.project_declaration,
        )

    def _publish_foreground(self):
        self._alive()
        staged, config = self._foreground, self._projection
        if staged is None:
            return ProjectionReply(
                error="Projection requires a confirmed foreground staging receipt"
            )
        try:
            binding = self._open_projection(staged)
        except (
            DatabaseCallError,
            DatabaseNotDispatched,
            DatabaseUnavailable,
            ValueError,
        ) as error:
            return ProjectionReply(error=str(error))
        return self._publish(binding, config.job, staged)

    def _publish(self, binding, job, staged):
        self._ready = None
        self._reserved_projection = job
        try:
            reply = publish_atoms_and_relations(
                binding, job, staged, self._projection.image
            )
        except BaseException:
            self.uncertain = True
            raise
        if reply.is_unknown or (
            reply.result is not None
            and not correlates(binding, job, staged, reply)
        ):
            self.uncertain = True
            return (
                reply
                if reply.is_unknown
                else ProjectionReply(
                    error="uncorrelated_projection", is_unknown=True
                )
            )
        self._reserved_projection = None
        if reply.result is not None:
            self._alive()
            self._ready = reply.result
            self._published_binding = binding
        return reply

    def find_pending_formal_work(self, reader, invocation):
        """Discover on the settled Project projection; this call cannot dispatch a builder."""
        with self._lifecycle:
            binding, publication = self._published_binding, self.readiness
            if (
                binding is None
                or publication is None
                or self.uncertain
                or binding.confirmed_foreground != publication.staged
            ):
                raise ValueError(
                    "Pending formal work requires the settled Project publication"
                )
            return reader.pending(binding, invocation)

    def rebuild_ready_canon(
        self,
        stores,
        invocation,
        blueprint,
        lean,
        compiler,
        *,
        reuse_canonical_imports=False,
        project_config=None,
    ):
        """Rebuild and refresh under the same owner lock; nothing retries an unknown write."""
        from .canon_rebuild import CanonRefreshError, rebuild_canon

        with self._lifecycle:
            binding, prior = self._published_binding, self.readiness
            if binding is None or prior is None or self.uncertain:
                raise RuntimeError(
                    "Canon requires a live and settled Atom publication"
                )
            image = self._projection.image
            if lean != image.lean or (
                project_config is not None
                and project_config.canonical != self._canonical_image
            ):
                raise ValueError(
                    "Canon requires the admitted compiler and Canonical package"
                )
            self._ready = None
            try:
                imports = (
                    (image.model, image.package)
                    if reuse_canonical_imports
                    else None
                )
                canon = rebuild_canon(
                    stores,
                    binding,
                    prior,
                    invocation,
                    blueprint,
                    image,
                    compiler,
                    canonical_imports=imports,
                    project_config=project_config,
                )
            except CanonRefreshError as error:
                if error.is_unknown:
                    self.uncertain = True
                    self._reserved_projection = error.job
                raise
            except DatabaseOutcomeUnknown:
                self.uncertain = True
                raise
            except KeyboardInterrupt, SystemExit:
                self.uncertain = True
                raise
            self._alive()
            self._projection = replace(self._projection, image=canon.image)
            self._ready = canon.refresh.result
            return canon, canon.refresh

    def advance_ready_watch(self, attempt_id, generation):
        """Drain one queued batch while Ready; never replay a failed settlement."""
        with self._lifecycle:
            if self.readiness is None or self.uncertain:
                return None
            try:
                return self.poll_with_projection(attempt_id, generation)
            except BaseException:
                self._ready = None
                raise

    def poll(self, attempt_id, generation, timeout: float | None = None):
        step = self.poll_with_projection(attempt_id, generation, timeout)
        return None if step is None else require_projected_staging(step)

    def poll_with_projection(
        self, attempt_id, generation, timeout: float | None = None
    ) -> ForegroundStart | None:
        with self._lifecycle:
            prior, current = self._ready, self._published_binding
            if prior is None or current is None or self.uncertain:
                raise RuntimeError(
                    "Foreground projection did not settle as Ready, or the regular projection is blocked"
                )
            stage = super().poll(attempt_id, generation, timeout)
            if stage is None:
                return None
            if stage.result is None:
                self._ready = None
                self.uncertain = stage.is_unknown
                return ForegroundStart(stage, None)
            binding = replace(
                current,
                confirmed_foreground=stage.result,
                prior_publication=prior,
                canon_model_commit=None,
            )
            job = replace(
                prior.job,
                job_id=f"{self._projection.job.job_id}-regular-{attempt_id}",
            )
            return ForegroundStart(
                stage, self._publish(binding, job, stage.result)
            )
