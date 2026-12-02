"""Poll committed formal inputs and coordinate rebuilds for one Project."""

import logging
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from threading import Event, Thread
from typing import Literal

_LOG = logging.getLogger(__name__)
POLL_SECONDS = 0.1


@dataclass(frozen=True)
class FormalJob:
    project: str
    rebuilder: Literal["model_build", "structure_refresh"]
    scope: str
    digest: str | None
    basis: tuple[str, str]


def read_committed_jobs(reader):
    """Read the Project-scoped pending hashes and their basis in one SELECT."""
    rows = reader.select(
        "SELECT * FROM int.pending_formal_rebuilds ORDER BY rebuilder, scope"
    )
    jobs = []
    for project, rebuilder, scope, digest, source, catalog in rows:
        if project != reader.instance_id:
            raise ValueError("Formal rebuild belongs to a different Project")
        jobs.append(
            FormalJob(project, rebuilder, scope, digest, (source, catalog))
        )
    return jobs


@dataclass(frozen=True)
class FormalSnapshot:
    job: FormalJob
    inputs: object


@dataclass(frozen=True)
class FormalCandidate:
    output: object
    rename: object = None


@dataclass(frozen=True)
class RenameRestage:
    snapshot: FormalSnapshot
    receipt: object
    source_confirmed_absent: bool
    destination_witness: str
    destination_component: str
    realization_generation: str | None
    realization_paths_confirmed: bool


def _restage_matches(job, plan, receipt, staged):
    return not (
        staged is None
        or staged.receipt != receipt
        or staged.source_confirmed_absent is not True
        or staged.destination_witness != plan.witness
        or staged.destination_component != job.scope
        or (
            plan.requires_realization
            and (
                not staged.realization_generation
                or staged.realization_paths_confirmed is not True
            )
        )
    )


def rebuild_formal(
    job, *, read, build, publish, rename, restage, remember_rename
):
    """Publish only the exact candidate accepted for a committed basis."""
    snapshot = read(job)
    if snapshot is None or snapshot.job != job:
        return False
    candidate = build(snapshot)
    if (
        candidate is None
    ):  # The builder rejected the input, including fallback.
        return False
    if candidate.rename is None:
        return publish(job, candidate.output)

    if (
        job.rebuilder != "structure_refresh"
        or candidate.rename.project != job.project
        or candidate.rename.component_id != job.scope
        or not remember_rename(job, candidate.rename)
    ):
        return False
    current = read(job)
    if current is None or current.job != job:
        return False
    receipt = rename(candidate.rename, job.basis)
    if receipt.plan != candidate.rename or receipt.basis != job.basis:
        return False
    staged = restage(job, receipt)
    if not _restage_matches(job, candidate.rename, receipt, staged):
        return False
    refreshed = staged.snapshot
    old_key = job.project, job.rebuilder, job.scope, job.digest
    new = refreshed.job
    if (new.project, new.rebuilder, new.scope, new.digest) != old_key:
        return False
    candidate = build(refreshed)
    if candidate is None or candidate.rename is not None:
        return False
    return publish(
        new,
        candidate.output,
        realization_generation=staged.realization_generation,
    )


class FormalRebuildWatcher:
    """Keep polling during builds and serialize writes to the shared catalog."""

    def __init__(self, read_pending, rebuild):
        self._stop = Event()
        self._thread = Thread(
            name="formal-rebuilds",
            target=self._poll,
            args=(read_pending, rebuild),
            daemon=True,
        )

    def start(self):
        self._thread.start()

    def stop(self):
        self._stop.set()
        self._thread.join()

    def _poll(self, read_pending, rebuild):
        active = None
        previous_scope = None
        last_read_error = None
        with ThreadPoolExecutor(max_workers=1) as workers:
            while not self._stop.is_set():
                if active is not None and active.done():
                    error = active.exception()
                    if error is not None:
                        _LOG.error("Formal rebuild failed", exc_info=error)
                    active = None
                try:
                    jobs = tuple(read_pending())
                    last_read_error = None
                except (OSError, RuntimeError, ValueError) as error:
                    if last_read_error != str(error):
                        _LOG.exception("Formal rebuild poll failed")
                    last_read_error = str(error)
                    jobs = ()
                if active is None and jobs and not self._stop.is_set():
                    job = next(
                        (
                            job
                            for job in jobs
                            if job.rebuilder == "model_build"
                        ),
                        None,
                    )
                    if job is None:
                        index = next(
                            (
                                i
                                for i, item in enumerate(jobs)
                                if item.scope == previous_scope
                            ),
                            -1,
                        )
                        job = jobs[(index + 1) % len(jobs)]
                    previous_scope = job.scope
                    active = workers.submit(rebuild, job)
                self._stop.wait(POLL_SECONDS)
