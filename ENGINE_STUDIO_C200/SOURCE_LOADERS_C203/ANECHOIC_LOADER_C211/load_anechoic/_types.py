"""Values crossing the admitted watcher, capture, and C211 staging ports."""

from typing import Annotated, Literal

from pydantic import (
    ConfigDict,
    InstanceOf,
    ValidatorFunctionWrapHandler,
    WrapValidator,
)
from pydantic.dataclasses import dataclass


_RECORD_CONFIG = ConfigDict(
    strict=True, extra="forbid", revalidate_instances="never"
)


def _retain_tuple(value: object, validate: ValidatorFunctionWrapHandler):
    """Validate tuple members without replacing an unchanged port value."""
    checked = validate(value)
    if isinstance(value, tuple) and all(
        original is item for original, item in zip(value, checked, strict=True)
    ):
        return value
    return checked


type _PortTuple[T] = Annotated[tuple[T, ...], WrapValidator(_retain_tuple)]


@dataclass(frozen=True, config=_RECORD_CONFIG)
class Scope:
    project: str
    runtime: str
    instance_id: str


@dataclass(frozen=True, config=_RECORD_CONFIG)
class WatcherAdmission:
    scope: Scope
    watcher_id: str
    roots: _PortTuple[str]
    project_declaration: str | None = None

    @property
    def coverage(self):
        return (
            self.roots
            if self.project_declaration is None
            else (*self.roots, self.project_declaration)
        )


@dataclass(frozen=True, config=_RECORD_CONFIG)
class Change:
    kind: Literal["created", "changed", "renamed", "removed"]
    path: str
    to_path: str | None = None

    @property
    def paths(self):
        if self.kind == "renamed" and self.to_path is not None:
            return self.path, self.to_path
        return (self.path,)


@dataclass(frozen=True, config=_RECORD_CONFIG)
class LoadRequest:
    attempt_id: str
    scope: Scope
    watcher_id: str
    generation: str
    previous_generation: str | None
    phase: Literal["foreground", "continuous"]
    covered_paths: _PortTuple[str]
    changes: _PortTuple[Change]
    basis: str | None = None
    covered_since: str | None = None
    covered_through: str | None = None


@dataclass(frozen=True, config=_RECORD_CONFIG)
class StagedAtom:
    filename: str
    filepath: str
    header: object
    content: object


@dataclass(frozen=True, config=_RECORD_CONFIG)
class IngestionIssue:
    filename: str
    filepath: str
    code: str
    message: str


@dataclass(frozen=True, config=_RECORD_CONFIG)
class Removed:
    filepath: str


@dataclass(frozen=True, config=_RECORD_CONFIG)
class CapturedChange:
    change: Change
    carrier: StagedAtom | IngestionIssue | Removed


@dataclass(frozen=True, config=_RECORD_CONFIG)
class Capture:
    changes: _PortTuple[CapturedChange]
    enumerated_roots: _PortTuple[str] | None = None


@dataclass(frozen=True, config=_RECORD_CONFIG)
class CommitReceipt:
    connection_id: str
    transaction_id: str
    commit_id: str


@dataclass(frozen=True, config=_RECORD_CONFIG)
class StagingCommit:
    request: LoadRequest
    database_commit: CommitReceipt
    format_issues: _PortTuple[str]
    confirmed_effects: _PortTuple[CommitReceipt]


class LoadError(Exception):
    def __init__(
        self,
        code,
        *,
        cause=None,
        confirmed_effects=(),
        additional_errors=(),
        trace=None,
    ):
        super().__init__(code)
        self.code = code
        self.cause = cause
        self.confirmed_effects = confirmed_effects
        self.additional_errors = additional_errors
        self.trace = trace

    @property
    def is_unknown(self) -> bool:
        """Match Lean's PipelineReply.is_unknown without discarding the primary error."""
        return self.code == "commit_outcome_unknown" or any(
            error.is_unknown for error in self.additional_errors
        )


@dataclass(frozen=True, config=_RECORD_CONFIG)
class PipelineReply:
    """The callable EP23 observation: one result or a primary typed error.

    Additional errors retain failure-marker faults without replacing the primary
    staging/capture error. Warnings are empty until the C209 port exposes them.
    """

    result: StagingCommit | None = None
    error: InstanceOf[LoadError] | None = None
    warnings: _PortTuple[object] = ()
    confirmed_effects: _PortTuple[CommitReceipt] = ()

    def __post_init__(self):
        if (self.result is None) == (self.error is None):
            raise ValueError(
                "PipelineReply requires exactly one result or error"
            )

    @property
    def additional_errors(self) -> tuple[LoadError, ...]:
        return () if self.error is None else self.error.additional_errors

    @property
    def is_unknown(self) -> bool:
        return self.error is not None and self.error.is_unknown
