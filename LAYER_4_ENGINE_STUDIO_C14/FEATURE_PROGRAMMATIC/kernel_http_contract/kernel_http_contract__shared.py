"""Process contract for the Project-bound Kernel."""

from pathlib import PurePosixPath
from typing import Annotated, Literal
from uuid import UUID

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    NativeProjectSelection,
    RealizationOptions,
)
from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    StrictInt,
    StrictStr,
    TypeAdapter,
)

KERNEL_PROCESS_MODULE = "FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_process"
HEALTH_PATH = "/health"
STARTUP_PUBLICATION_PATH = "/database/startup-publication"
DATABASE_PATH = "/database"
LIFECYCLE_REQUEST_PATH = "/database/lifecycle-request"
ATOM_PUBLICATION_PATH = "/database/atom-publication"
GRAPH_PUBLICATION_PATH = "/database/graph-publication"
REBUILD_PUBLICATION_PATH = "/database/rebuild-publication"
FORMAL_PUBLICATION_PATH = "/database/formal-publication"
SELECTED_LAUNCH_HEADER = "X-Anechoic-Selected-Launch"
WORKER_RUNS_PATH = "/jobs/worker-runs"
DELIVERY_MODES = ("file", "inline", "auto")

DATABASE_OPERATIONS = (
    "status",
    "startup_graph_basis",
    "interface_call",
    "run",
    "check",
    "page",
    "schema",
    "save_view",
    "load",
    "saved_list",
    "rebuild_basis",
    "complete_lifecycle",
    "atom_document",
    "atom_basis",
    "graph_basis",
    "source_events",
)


def _watcher_uuid(value: str) -> str:
    identifier = UUID(value)
    if identifier.int == 0 or str(identifier) != value:
        raise ValueError("Watcher identity must be a nonzero canonical UUID")
    return value


type _WatcherUUID = Annotated[StrictStr, AfterValidator(_watcher_uuid)]


class KernelBinding(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    selection: NativeProjectSelection
    model_pin: tuple[str, str, str]
    relation_types: frozenset[str]
    inverses: dict[str, str]
    requires_atom_state: bool
    requires_atom_header: bool
    requires_manifest_summary: bool
    ticket_labels: tuple[str, ...]
    status_domains: dict[str, set[str]]
    realization_options: RealizationOptions | None
    watcher_owner_epoch: _WatcherUUID | None = None


PROJECT_SELECTION = TypeAdapter(NativeProjectSelection)


def _source_path(value):
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or path.as_posix() != value:
        raise ValueError("Source event path must be Project-relative")
    return value


type _SourcePath = Annotated[StrictStr, AfterValidator(_source_path)]


class _SourceEvent(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    operation: Literal["create", "update", "remove", "rename", "move"]
    old_path: _SourcePath | None
    new_path: _SourcePath | None


SOURCE_EVENTS = TypeAdapter(list[_SourceEvent])


type _Sha256 = Annotated[StrictStr, Field(pattern=r"^[0-9a-f]{64}$")]


class WatcherBatch(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    instance_id: _Sha256
    manifest_sha256: _Sha256
    batch_id: _WatcherUUID
    owner_epoch: _WatcherUUID
    delivery_sequence: Annotated[StrictInt, Field(gt=0)]
    events: list[_SourceEvent]


class WatcherReceipt(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    instance_id: _Sha256
    manifest_sha256: _Sha256
    batch_id: _WatcherUUID
    owner_epoch: _WatcherUUID
    delivery_sequence: Annotated[StrictInt, Field(gt=0)]
    payload_sha256: _Sha256


class WatcherBatchReply(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    receipt: WatcherReceipt
    sql_state: Literal["committed", "uncommitted", "unknown"]
    delivery_state: Literal["active", "completed", "fenced"]


class WatcherBatchAck(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    receipt: WatcherReceipt
    disposition: Literal["completed", "fenced"]


class CurrentWatcherAtomAttempt(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    watcher_receipt: WatcherReceipt
    generation: _WatcherUUID
    submitted_epoch: Annotated[StrictInt, Field(ge=0)]
    model_pin: tuple[str, str, str]
    operation: Literal["capture", "capture_delta"]
    paths: list[_SourcePath]


class CurrentWatcherAtomProof(CurrentWatcherAtomAttempt):
    accepted_epoch: Annotated[StrictInt, Field(gt=0)]


class AtomBasisRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    events: list[_SourceEvent]
    directories: set[_SourcePath]
    full: bool = False
    archive: bool = False
    selection: NativeProjectSelection | None
    watcher_commit: CurrentWatcherAtomAttempt | None = None


class GraphBasisRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    events: list[_SourceEvent]
    full: bool = False


class CaptureUpload(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    generation: UUID


class StartupPublication(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    instance_id: str
    model_pin: tuple[str, str, str]
    selection: NativeProjectSelection | None = None


class AtomPublication(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    instance_id: str
    model_pin: tuple[str, str, str]
    epoch: int
    operation: Literal["capture", "capture_delta"]
    paths: list[_SourcePath]
    archive: bool = False
    selection: NativeProjectSelection | None
    watcher_receipt: WatcherReceipt | None = None


class GraphPublication(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    instance_id: str
    model_pin: tuple[str, str, str]
    epoch: int
    events: list[_SourceEvent]
    full: bool = False


class RebuildPublication(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    instance_id: str
    model_pin: tuple[str, str, str]
    atom_epoch: int
    graph_epoch: int
    target: str
    selection: NativeProjectSelection | None
    has_graph: bool
    has_capture: bool


class FormalJobBasis(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    project: str
    rebuilder: Literal["model_build", "structure_refresh"]
    scope: str
    digest: str | None
    basis: tuple[str, str]


class FormalPublication(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    instance_id: str
    model_pin: tuple[str, str, str]
    job: FormalJobBasis
    binding: KernelBinding
    realization_generation: str | None = None


class StaleProjectionBasis(ValueError):
    """The caller needs inputs from the latest published generation."""


class QueryExecutionError(RuntimeError):
    """A submitted read query failed while the Workbench remains usable."""


class WorkbenchUnavailableError(RuntimeError):
    """The Workbench owner cannot safely continue until restart."""
