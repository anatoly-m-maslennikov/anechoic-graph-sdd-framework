"""Dispatch explicitly admitted C115 Workbench operations."""

from pathlib import Path

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write import (
    KernelWriteError,
    open_write,
)
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    QueryExecutionError,
    WorkbenchUnavailableError,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

_WORKBENCH_DIRECT = ("run", "page", "check", "schema", "load", "saved_list")
_WORKBENCH_INTERFACE = (
    "query_log_list",
    "query_log_get",
    "workspace_open",
    "workspace_list",
    "workspace_get",
    "view_create",
    "view_duplicate",
    "view_list",
    "view_get",
    "view_update",
    "view_run",
    "view_check",
    "view_fetch",
    "view_focus",
    "view_rename",
    "view_remove",
)
_WORKBENCH_SAVE = ("run_save", "view_run_save", "save_view", "view_save")
_EXPORT_DIRECTORY = Path(".anechoic_tmp/workbench/query_results")


def _effective_operation(operation, args, kwargs):
    if operation == "interface_call":
        if len(args) != 2 or kwargs or not isinstance(args[1], dict):
            raise ValueError(
                "Expected one Workbench interface operation and arguments"
            )
        name, options = args
        if name == "view_save":
            return name
        if name not in _WORKBENCH_INTERFACE:
            raise ValueError("Unknown Workbench interface operation")
    elif operation == "save_view" or operation in _WORKBENCH_DIRECT:
        name, options = operation, kwargs
    else:
        raise WorkbenchUnavailableError("C115 operation is unavailable")
    if name in ("run", "view_run"):
        save = options.get("save", False)
        if type(save) is not bool:
            raise ValueError("save must be a boolean")
        if save:
            return f"{name}_save"
    return name


def workbench_operation(owner, operation, args, kwargs):
    effective = _effective_operation(operation, args, kwargs)
    grant = next(
        grant
        for names, grant in owner._workbench_grants.items()
        if effective in names
    )
    writer = open_write(
        owner.socket,
        owner.instance,
        credential=grant,
        timeout=runtime_timeout("request"),
    )
    try:
        value = writer.operation(operation, args, kwargs)
    except KernelWriteError as error:
        code = error.receipt.get("code")
        if code == "value_error":
            raise ValueError(str(error)) from error
        if code == "query_error":
            raise QueryExecutionError(str(error)) from error
        raise WorkbenchUnavailableError(str(error)) from error
    artifact = value.get("result_file")
    if artifact is not None:
        path = Path(artifact["path"])
        if path.parent != _EXPORT_DIRECTORY or path.name == "..":
            raise WorkbenchUnavailableError("Invalid C115 Result export path")
        artifact["path"] = str(owner.socket.parent / path)
    return value
