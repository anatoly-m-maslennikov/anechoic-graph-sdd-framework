"""Structured blocking failure shared by Studio Runtime contracts."""

from collections.abc import Mapping


class ExplicitBlockingRuntimeFailure(Exception):
    """A caller-declared runtime failure that prevents safe operation."""

    def __init__(
        self,
        code: str,
        message: str,
        details: Mapping[str, object] | None = None,
    ) -> None:
        self.code = code
        self.message = message
        self.details = dict(details or {})
        super().__init__(message)
