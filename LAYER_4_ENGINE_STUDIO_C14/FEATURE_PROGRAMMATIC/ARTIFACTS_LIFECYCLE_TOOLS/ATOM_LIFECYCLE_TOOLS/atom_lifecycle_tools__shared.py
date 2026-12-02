"""Compose the new Atom Tools with the L0 read-only Project catalog."""

import asyncio
from functools import partial
from pathlib import Path

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CHANGE_ATOM_STATUS.change_atom_status__pub import (
    run_change_status,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CREATE_UPDATE_ATOM.create_update_atom__pub import (
    StaleDraft,
    run_create_update,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub import (
    KernelReadError,
)
from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
    tool_failure as failure,
)
from pydantic import BaseModel, ConfigDict, Field
from runtime_settings_CS7.runtime_settings_CS7__public import (
    atom_lifecycle_read_mode,
    runtime_timeout,
)

from .ATOM_FILE_READER.atom_file_reader__pub import AtomFileReader
from .ATOM_FILE_WRITER.project_mount_grant import ProjectWriteGrant
from .lifecycle_formal_client import validate_candidate

CREATE = "atom_lifecycle_create_update_atom"
CHANGE = "atom_lifecycle_change_atom_status"


class _Arguments(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class _Create(_Arguments):
    atom_id: str | None = None
    copy_atom: bool = Field(default=False, alias="copy")
    edit: bool = False
    expected_updated_at: str | None = None
    remove_relations: list[dict] | None = None
    header: dict | None = None
    summary: str | None = None
    content: str | None = None


class _Change(_Arguments):
    atom_id: str = Field(min_length=1)
    target_status: str = Field(min_length=1)
    version: int | None = Field(default=None, ge=1)


_TOOLS = {
    CREATE: (
        _Create,
        "Create, revise, or copy a Draft, or edit a Draft or Current Ticket Asset.",
    ),
    CHANGE: (
        _Change,
        "Apply an admitted Status change and return verified file effects.",
    ),
}


def descriptors():
    return {
        name: {
            "name": name,
            "description": summary,
            "inputSchema": model.model_json_schema(),
            "annotations": {
                "readOnlyHint": False,
                "destructiveHint": False,
                "idempotentHint": False,
                "openWorldHint": False,
            },
        }
        for name, (model, summary) in _TOOLS.items()
    }


async def invoke(
    name, arguments, database_socket, binding, instance_id, *, current=False
):
    return await asyncio.to_thread(
        invoke_sync,
        name,
        arguments,
        database_socket,
        binding,
        instance_id,
        current=current,
    )


def invoke_sync(
    name, arguments, database_socket, binding, instance_id, *, current=False
):
    if database_socket is None or binding is None:
        return failure(
            "workbench_unavailable", "Admitted Project catalog is unavailable"
        )
    try:
        args = (
            _TOOLS[name][0]
            .model_validate(arguments)
            .model_dump(exclude_unset=True, by_alias=True)
        )
    except (KeyError, TypeError, ValueError):
        return failure(
            "tool_input_invalid", "Invalid Atom lifecycle arguments"
        )
    if not AtomFileReader(
        Path(binding["root"]), binding["project_prefix"]
    ).matches_digest(binding["manifest_path"], binding["manifest_sha256"]):
        return failure(
            "project_manifest_reload_required",
            "Restart the Project runtime after a Project Manifest change",
        )
    try:
        value = _execute(
            name, args, database_socket, binding, instance_id, current
        )
    except KernelReadError as error:
        return failure("workbench_unavailable", str(error))
    except StaleDraft as error:
        return failure("source_changed", str(error))
    except (TypeError, ValueError, FileExistsError) as error:
        return failure("tool_input_invalid", str(error))
    except (OSError, RuntimeError) as error:
        return failure("lifecycle_write_failed", str(error))
    return {"result": {"value": value, "text": None}}


def _execute(name, args, socket, binding, instance, current):
    database_connection = {
        "socket": socket,
        "instance": instance,
        "timeout": runtime_timeout("request"),
        "validate": partial(
            validate_candidate, timeout=runtime_timeout("lifecycle")
        ),
    }
    receipt, generation = _run_tool(
        name,
        binding,
        database_connection,
        {**args, "read_mode": atom_lifecycle_read_mode()},
        current=current,
    )
    return {
        "status": "completed",
        "source": receipt,
        "publication": {
            "state": "pending",
            "input_generation": generation,
        },
    }


def _run_tool(name, binding, database_connection, args, *, current):
    instance = database_connection["instance"]
    if name == CHANGE:
        return run_change_status(
            binding,
            database_connection,
            args,
            write_grant=_write_grant(binding, instance, "change_status"),
            current=current,
        )
    return run_create_update(
        binding,
        database_connection,
        args,
        write_grant=_write_grant(binding, instance, "create_update"),
    )


def _write_grant(binding, instance, operation):
    root = Path(binding["root"])
    return ProjectWriteGrant(
        component="C111",
        channel="PROJECT_MOUNT",
        root=root,
        instance=instance,
        manifest_sha256=binding["manifest_sha256"],
        operation=operation,
        scopes=(root,),
    )
