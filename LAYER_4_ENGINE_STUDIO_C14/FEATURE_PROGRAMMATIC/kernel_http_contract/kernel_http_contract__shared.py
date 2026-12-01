"""Process contract for the Project-bound Kernel."""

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
)


class QueryExecutionError(RuntimeError):
    """A submitted read query failed while the Workbench remains usable."""


class WorkbenchUnavailableError(RuntimeError):
    """The Workbench owner cannot safely continue until restart."""
