"""One Project's bounded, private live staging owner (not an EP11 endpoint).

Caller supplies an existing disposable Project, prepared C202/C211 catalog, and
C209-issued RW connection and independent statement/batch authorities. This
owner neither issues grants nor provisions a database. No retry/reconciliation
is inferred from a failed or uncertain C211 attempt.
"""

from threading import RLock
from typing import Annotated
from uuid import uuid4

from pydantic import ConfigDict, InstanceOf, WrapValidator
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic import (
    LoadRequest,
    PipelineReply,
    WatcherAdmission,
    load_anechoic,
)
from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.staging_sources import (
    ProjectionError,
    initial_changes,
    watched_changes,
)
from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.watch.source_watcher__pub import (
    SourceWatcher,
)

from ._staging_binding import ProjectStagingBinding, identifier


class StagingUncertain(RuntimeError):
    """The owner cannot certify settlement; inspect status, do not retry."""


def _retain_events(value, validate):
    """Keep the caller's snapshot of raw events after checking its shape."""
    validate(value)
    return value


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class StagingStatus:
    active: bool
    frozen: bool
    uncertain: bool
    generation: str | None
    watcher_id: str
    pending: LoadRequest | None
    in_flight: bool
    last_reply: PipelineReply | None
    raw_events: Annotated[
        tuple[InstanceOf[dict], ...], WrapValidator(_retain_events)
    ]
    reason: str | None


class ProjectStagingRuntime:
    """A serialized, single-use owner of one real SourceWatcher and C211 cursor.

    `start` begins observation *before* initial inventory. `poll` never drains
    another batch until the previous one has an exact successful stage receipt.
    A non-success freezes dispatch; `stop` closes the observer but retains the
    failed/uncertain request and reply for the caller's reconciliation policy.
    """

    def __init__(
        self,
        binding: ProjectStagingBinding,
        *,
        watcher_id=None,
        _watcher_factory=None,
    ):
        binding.verify()
        if watcher_id is not None and not identifier(watcher_id):
            raise ValueError("Invalid watcher identity")
        self._binding = binding
        self.watcher_id = watcher_id or f"c201-{uuid4().hex}"
        declaration = (
            str(binding.project_declaration)
            if binding.project_declaration is not None
            else None
        )
        self.admission = WatcherAdmission(
            binding.scope,
            self.watcher_id,
            (str(binding.control_root),),
            declaration,
        )
        self._watcher_factory = _watcher_factory or SourceWatcher
        self._watcher = None
        self._lock = RLock()
        self._active = False
        self._closed = False
        self._frozen = False
        self._uncertain = False
        self._reason = None
        self._generation = None
        self._pending = None
        self._raw_events = ()
        self._in_flight = False
        self._last_reply = None
        self._attempts = set()
        self._generations = set()

    @property
    def status(self):
        with self._lock:
            return StagingStatus(
                self._active,
                self._frozen,
                self._uncertain,
                self._generation,
                self.watcher_id,
                self._pending,
                self._in_flight,
                self._last_reply,
                tuple(dict(event) for event in self._raw_events),
                self._reason,
            )

    def _new_request(self, attempt_id, generation, phase, changes):
        if (
            not identifier(attempt_id)
            or not identifier(generation)
            or attempt_id in self._attempts
            or generation in self._generations
        ):
            raise ValueError("Invalid or reused staging identity")
        return LoadRequest(
            attempt_id,
            self.admission.scope,
            self.watcher_id,
            generation,
            self._generation,
            phase,
            self.admission.coverage,
            changes,
        )

    def _freeze(self, reason, *, uncertain=False):
        self._frozen = True
        self._uncertain = uncertain
        self._reason = reason

    def _dispatch(self, request, events=()):
        self._pending = request
        self._raw_events = events
        self._attempts.add(request.attempt_id)
        self._generations.add(request.generation)
        self._in_flight = True
        try:
            binding = self._binding
            reply = load_anechoic(
                binding.adapter,
                binding.writer,
                self.admission,
                request,
                statement_grant=binding.statement_grant,
                batch_grant=binding.batch_grant,
            )
        except BaseException:
            self._freeze("staging invocation did not settle", uncertain=True)
            raise
        finally:
            self._in_flight = False
        self._last_reply = reply
        if reply.error is not None:
            self._freeze(
                "staging attempt did not succeed", uncertain=reply.is_unknown
            )
            return reply
        commit = reply.result
        if commit is None:
            self._freeze("staging reply omitted settlement", uncertain=True)
            raise StagingUncertain("staging reply omitted settlement")
        effects = commit.confirmed_effects
        if (
            commit.request != request
            or commit.database_commit.transaction_id
            != request.attempt_id + "/stage"
            or len(effects) != 2
            or reply.confirmed_effects != effects
            or effects[0].transaction_id != request.attempt_id + "/start"
            or effects[1] != commit.database_commit
            or any(
                effect.connection_id != self._binding.writer.connection_id
                or not effect.commit_id
                for effect in effects
            )
        ):
            self._freeze("uncorrelated staging receipts", uncertain=True)
            raise StagingUncertain(self._reason)
        self._generation = request.generation
        self._pending = None
        self._raw_events = ()
        return reply

    def start(self, attempt_id, generation):
        with self._lock:
            if self._active or self._closed or self._frozen:
                raise RuntimeError("This staging owner cannot start again")
            self._new_request(attempt_id, generation, "foreground", ())
            root, control = (
                self._binding.project_root,
                self._binding.control_root,
            )
            watcher = (
                self._watcher_factory(root, control)
                if self.admission.project_declaration is None
                else self._watcher_factory(
                    root, control, watch_root_files=True
                )
            )
            self._watcher = watcher
            self._active = True
            try:
                watcher.start()
            except BaseException:
                try:
                    watcher.close()
                except BaseException:
                    self._freeze(
                        "watcher startup close did not settle", uncertain=True
                    )
                    raise
                self._active = False
                self._closed = True
                raise
            try:
                changes = initial_changes(self.admission)
            except BaseException:
                self._freeze("foreground inventory did not complete")
                raise
            return self._dispatch(
                self._new_request(
                    attempt_id, generation, "foreground", changes
                )
            )

    def poll(self, attempt_id, generation, timeout: float | None = None):
        """Drain queued events immediately unless given a bounded wait interval."""
        with self._lock:
            if not self._active or self._frozen or self._generation is None:
                raise RuntimeError(
                    "Staging is not ready to consume watcher events"
                )
            if timeout is not None and (
                not isinstance(timeout, (int, float)) or not 0 <= timeout <= 30
            ):
                raise ValueError("Invalid bounded watcher timeout")
            wait = 0 if timeout is None else timeout
            self._new_request(attempt_id, generation, "continuous", ())
            watcher = self._watcher
            if watcher is None:
                raise RuntimeError("Active staging requires an owned watcher")
            try:
                events, changes = watched_changes(
                    watcher,
                    self._binding.project_root,
                    self.admission.roots,
                    wait,
                    project_declaration=self.admission.project_declaration,
                )
            except ProjectionError as error:
                self._raw_events = error.events
                self._freeze("watcher batch could not be projected")
                raise
            except BaseException:
                self._freeze("watcher read did not settle", uncertain=True)
                raise
            if not changes:
                return None
            return self._dispatch(
                self._new_request(
                    attempt_id, generation, "continuous", changes
                ),
                events,
            )

    def stop(self):
        with self._lock:
            if self._active:
                watcher = self._watcher
                if watcher is None:
                    raise RuntimeError(
                        "Active staging requires an owned watcher"
                    )
                try:
                    watcher.close()
                except BaseException:
                    self._freeze(
                        "watcher shutdown did not settle", uncertain=True
                    )
                    raise
                self._active = False
            self._closed = True
            return self.status
