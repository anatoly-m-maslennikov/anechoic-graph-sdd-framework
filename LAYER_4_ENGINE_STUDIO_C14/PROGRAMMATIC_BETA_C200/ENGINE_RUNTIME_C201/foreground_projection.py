"""Private C201 foreground readiness from a settled native C217 publication."""

from dataclasses import dataclass

from ..LIBRARIES.DB_ADAPTER_C209 import BatchAdmissionContext
from ..PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations import (
    ImageBasis, ProjectionBinding, ProjectionJob, ProjectionReply, publish_atoms_and_relations,
)
from ..SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic import PipelineReply, StagingCommit
from .live_project_owner import LiveProjectOwner
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._c209 import (
    AdmissionContext, DatabaseCallError, DatabaseNotDispatched, DatabaseUnavailable,
)


@dataclass(frozen=True)
class ProjectionStartup:
    job: ProjectionJob
    image: ImageBasis
    read_open: AdmissionContext
    write_open: AdmissionContext
    read: AdmissionContext
    publish: BatchAdmissionContext
    fixture_component: str

    def verify(self, admission):
        selected = (self.read_open, self.write_open, self.read, self.publish)
        expected = ("open_read", "open_write", "read_sql", "publish_atoms_and_relations")
        scope_keys = ("project", "runtime", "instance_id", "database", "storage_id", "target")
        for context, operation in zip(selected, expected, strict=True):
            if (context.original_component != "C217" or context.operation != operation
                    or any(getattr(context, key) != getattr(admission.writer, key) for key in scope_keys)):
                raise ValueError("Foreign C217 scope or publication grant")
        if (type(self.publish) is not BatchAdmissionContext
                or any(type(ctx) is not AdmissionContext for ctx in selected[:3])
                or len({ctx.authority_ref for ctx in selected}) != len(selected)):
            raise ValueError("C217 requires separately issued read and publication authorities")


@dataclass(frozen=True)
class ForegroundStart:
    staging_reply: PipelineReply
    projection_reply: ProjectionReply | None


def correlates(binding, job, staged, reply):
    if reply.is_unknown or reply.error is not None or reply.result is None:
        return False
    result = reply.result
    commit = result.database_commit
    return (result.job == job and result.staged == staged == binding.confirmed_foreground
            and result.generation == f"{job.job_id}/atoms"
            and commit.connection_id == binding.writer.connection_id
            and commit.transaction_id == f"{job.job_id}/projection" and bool(commit.commit_id.strip()))


class ProjectingRuntime(LiveProjectOwner):
    """One disposable startup; no retry, inferred Ready, or recovered publication."""

    def __init__(self, admission, projection: ProjectionStartup, *, watcher_factory=None):
        projection.verify(admission)
        super().__init__(admission, watcher_factory=watcher_factory)
        self._projection = projection
        self._foreground: StagingCommit | None = None
        self._reserved_projection: ProjectionJob | None = None
        self._ready = None

    @property
    def readiness(self):
        with self._lifecycle:
            if self._stopped or self.process is None or self.process.poll() is not None:
                return None
            return self._ready

    @property
    def reserved_projection(self):
        with self._lifecycle:
            return self._reserved_projection

    def start(self, mode, attempt_id, generation, *, readiness_timeout=5):
        with self._lifecycle:
            if mode != "fresh":
                raise ValueError("Foreground projection requires a fresh disposable Project DB")
            # Caller does not supply or select a staging receipt. Keep the result
            # obtained by this owner from C211's actual foreground dispatch.
            stage = super().start(mode, attempt_id, generation, readiness_timeout=readiness_timeout)
            if stage.result is None:
                return ForegroundStart(stage, None)
            self._foreground = stage.result
            projection = self._publish_foreground()
            return ForegroundStart(stage, projection)

    def _open_projection(self, staged):
        config = self._projection
        ro, rw = self._adapter(config.read_open), self._adapter(config.write_open)
        reader = ro.open_read(f"{config.job.job_id}/open-ro")
        writer = rw.open_write(f"{config.job.job_id}/open-rw")
        stage = self.staging._binding
        return ProjectionBinding(self.admission.database_path, stage.adapter, stage.writer, staged,
                                 ro, reader, rw, writer, config.read, config.publish, config.fixture_component)

    def _publish_foreground(self):
        self._alive()
        staged, config = self._foreground, self._projection
        try:
            binding = self._open_projection(staged)
        except (DatabaseCallError, DatabaseNotDispatched, DatabaseUnavailable, ValueError) as error:
            return ProjectionReply(error=str(error))
        self._reserved_projection = config.job
        try:
            reply = publish_atoms_and_relations(binding, config.job, staged, config.image)
        except BaseException:
            self.uncertain = True
            raise
        if reply.is_unknown or (reply.result is not None and not correlates(binding, config.job, staged, reply)):
            self.uncertain = True
            return reply if reply.is_unknown else ProjectionReply(error="uncorrelated_projection", is_unknown=True)
        self._reserved_projection = None
        if reply.result is not None:
            self._alive()
            self._ready = reply.result
        return reply

    def poll(self, attempt_id, generation, timeout=0.0):
        with self._lifecycle:
            if self._ready is None or self.uncertain:
                raise RuntimeError("Foreground projection did not settle as Ready")
            return super().poll(attempt_id, generation, timeout)
