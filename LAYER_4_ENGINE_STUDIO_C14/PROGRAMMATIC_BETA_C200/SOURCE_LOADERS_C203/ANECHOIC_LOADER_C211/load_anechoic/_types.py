"""Values crossing the admitted watcher, capture, and C211 staging ports."""

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Scope:
    project: str
    runtime: str
    instance_id: str


@dataclass(frozen=True)
class WatcherAdmission:
    scope: Scope
    watcher_id: str
    roots: tuple[str, ...]


@dataclass(frozen=True)
class Change:
    kind: Literal["created", "changed", "renamed", "removed"]
    path: str
    to_path: str | None = None

    @property
    def paths(self):
        if self.kind == "renamed" and self.to_path is not None:
            return self.path, self.to_path
        return (self.path,)


@dataclass(frozen=True)
class LoadRequest:
    attempt_id: str
    scope: Scope
    watcher_id: str
    generation: str
    previous_generation: str | None
    phase: Literal["foreground", "continuous"]
    covered_paths: tuple[str, ...]
    changes: tuple[Change, ...]
    basis: str | None = None
    covered_since: str | None = None
    covered_through: str | None = None


@dataclass(frozen=True)
class StagedAtom:
    filename: str
    filepath: str
    header: object
    content: object


@dataclass(frozen=True)
class IngestionIssue:
    filename: str
    filepath: str
    code: str
    message: str


@dataclass(frozen=True)
class Removed:
    filepath: str


@dataclass(frozen=True)
class CapturedChange:
    change: Change
    carrier: StagedAtom | IngestionIssue | Removed


@dataclass(frozen=True)
class Capture:
    changes: tuple[CapturedChange, ...]
    enumerated_roots: tuple[str, ...] | None = None


@dataclass(frozen=True)
class CommitReceipt:
    connection_id: str
    transaction_id: str
    commit_id: str


@dataclass(frozen=True)
class StagingCommit:
    request: LoadRequest
    database_commit: CommitReceipt
    format_issues: tuple[str, ...]
    confirmed_effects: tuple[CommitReceipt, ...]


class LoadError(Exception):
    def __init__(self, code, *, cause=None, confirmed_effects=(), additional_errors=()):
        super().__init__(code)
        self.code = code
        self.cause = cause
        self.confirmed_effects = confirmed_effects
        self.additional_errors = additional_errors

    @property
    def is_unknown(self) -> bool:
        """Match Lean's PipelineReply.is_unknown without discarding the primary error."""
        return self.code == "commit_outcome_unknown" or any(error.is_unknown for error in self.additional_errors)
