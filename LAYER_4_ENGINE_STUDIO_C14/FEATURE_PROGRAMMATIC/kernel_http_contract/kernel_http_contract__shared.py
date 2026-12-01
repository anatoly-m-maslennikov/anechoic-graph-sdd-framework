"""Process contract for the Project-bound Kernel."""

from pathlib import PurePosixPath
from typing import Annotated, Literal, TypedDict

from pydantic import AfterValidator, StrictStr, TypeAdapter

KERNEL_PROCESS_MODULE = "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_process"
HEALTH_PATH = "/health"
DATABASE_PATH = "/database"
LIFECYCLE_REQUEST_PATH = "/database/lifecycle-request"
WORKER_RUNS_PATH = "/jobs/worker-runs"
DELIVERY_MODES = ("file", "inline", "auto")

DATABASE_OPERATIONS = (
    "status",
    "interface_call",
    "run",
    "check",
    "page",
    "schema",
    "save_view",
    "load",
    "saved_list",
    "rebuild",
    "complete_lifecycle",
    "atom_document",
    "source_events",
)


def _source_path(value):
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != value:
        raise ValueError("Source event path must be Project-relative")
    return value


type _SourcePath = Annotated[StrictStr, AfterValidator(_source_path)]


class _SourceEvent(TypedDict):
    operation: Literal["create", "update", "remove", "rename", "move"]
    old_path: _SourcePath | None
    new_path: _SourcePath | None


SOURCE_EVENTS = TypeAdapter(list[_SourceEvent])


class QueryExecutionError(RuntimeError):
    """A submitted read query failed while the Workbench remains usable."""


class WorkbenchUnavailableError(RuntimeError):
    """The Workbench owner cannot safely continue until restart."""
