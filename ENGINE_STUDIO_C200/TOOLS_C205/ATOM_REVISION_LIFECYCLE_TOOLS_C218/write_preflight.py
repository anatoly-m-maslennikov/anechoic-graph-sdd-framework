"""Bind one verified carrier to one C218 file dispatch."""

from collections.abc import Callable
from pathlib import Path

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ExactCreate:
    """File facts of a validated one-create plan; paths are writer-relative."""

    destination: Path
    source: Path
    source_bytes: bytes


class WritePreflight:
    def __init__(self, recheck: Callable[[], None]):
        self._recheck = recheck
        self._checked: bytes | None = None
        self._create: ExactCreate | None = None
        self._used = False

    def checked(self, candidate: bytes) -> None:
        if self._checked is not None or self._used:
            raise RuntimeError("C218 expected one checked candidate")
        self._checked = candidate

    def checked_create(self, candidate: bytes, plan: ExactCreate) -> None:
        """Bind file facts after the owner has validated the complete operation."""
        self.checked(candidate)
        self._create = plan

    def admit(self, candidate: bytes) -> None:
        if self._create is not None:
            raise ValueError(
                "The checked C218 plan only admits a guarded create"
            )
        self._admit(candidate)

    def admit_create(
        self,
        candidate: bytes,
        destination: Path,
        *,
        recheck_files: Callable[[ExactCreate], None] | None = None,
    ) -> None:
        plan = self._create
        if plan is None:
            self._admit(candidate)
            return
        if plan.destination != destination or recheck_files is None:
            raise ValueError(
                "The checked C218 create requires its exact destination and the writer guard"
            )
        self._admit(candidate)
        recheck_files(plan)

    def _admit(self, candidate: bytes) -> None:
        if self._used or self._checked is None or candidate != self._checked:
            raise ValueError(
                "File effect does not match the unused checked C218 candidate"
            )
        self._used = True
        self._recheck()
