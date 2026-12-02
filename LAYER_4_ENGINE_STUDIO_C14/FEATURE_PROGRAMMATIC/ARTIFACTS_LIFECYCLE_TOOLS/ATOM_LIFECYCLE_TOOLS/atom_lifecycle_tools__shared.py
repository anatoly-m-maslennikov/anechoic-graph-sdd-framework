"""Compose the new Atom Tools with the L0 read-only Project catalog."""

import asyncio
from functools import partial
from pathlib import Path
import re

from pydantic import BaseModel, ConfigDict, Field

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CHANGE_ATOM_STATUS.change_atom_status__pub import (
    run_change_status,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CREATE_UPDATE_ATOM.create_update_atom__pub import (
    StaleDraft,
    run_create_update,
)
from .project_database import open_lifecycle_database

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import (
    KernelReadError,
)
from runtime_settings_CS7.runtime_settings_CS7__public import (
    atom_lifecycle_read_mode,
    runtime_timeout,
)

from FEATURE_PROGRAMMATIC.tool_http_contract.tool_http_contract__shared import (
    tool_failure as failure,
)
from .ATOM_FILE_WRITER.project_mount_grant import ProjectWriteGrant
from .lifecycle_formal_client import validate_candidate
from .lifecycle_compat import (
    CHANGE,
    CREATE,
    CREATE_ASSET,
    EDIT_ASSET,
    compatibility_receipt,
    translate,
)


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
    CREATE: (_Create, "Create, revise, copy, or edit an exact Atom Draft."),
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
    name,
    arguments,
    database_socket,
    binding,
    instance_id,
    *,
    database_grant=None,
):
    return await asyncio.to_thread(
        invoke_sync,
        name,
        arguments,
        database_socket,
        binding,
        instance_id,
        database_grant=database_grant,
    )


async def invoke_current(
    name, arguments, database_socket, binding, instance_id
):
    """Dispatch a lifecycle call under C45's admitted Current lease."""
    return await invoke(name, arguments, database_socket, binding, instance_id)


def invoke_sync(
    name,
    arguments,
    database_socket,
    binding,
    instance_id,
    *,
    database_grant=None,
    complete=None,
):
    if database_socket is None or binding is None:
        return failure(
            "workbench_unavailable", "Admitted Project catalog is unavailable"
        )
    if database_grant is not None and (
        database_grant.component != "C111"
        or database_grant.instance_id != instance_id
    ):
        return failure(
            "workbench_unavailable", "Lifecycle catalog grant denied"
        )
    if name == "atom_lifecycle_archive" and "targets" in arguments:
        return _archive_many(
            arguments,
            database_socket,
            binding,
            instance_id,
            database_grant,
            complete,
        )
    try:
        command, args = _request(name, arguments)
    except KeyError, TypeError, ValueError:
        return failure(
            "tool_input_invalid", "Invalid Atom lifecycle arguments"
        )
    effects = []
    reply = _invoke_effect(
        name,
        command,
        args,
        database_socket,
        binding,
        instance_id,
        database_grant,
        effects.append if complete is not None else None,
    )
    return complete(reply, effects) if complete is not None else reply


def _invoke_effect(
    name, command, args, socket, binding, instance, grant, record_effect
):
    try:
        value = _execute(
            command, args, socket, binding, instance, grant, record_effect
        )
    except KernelReadError as error:
        return failure("workbench_unavailable", str(error))
    except StaleDraft as error:
        return failure("source_changed", str(error))
    except (TypeError, ValueError, FileExistsError) as error:
        return failure("tool_input_invalid", str(error))
    except (OSError, RuntimeError) as error:
        return failure("lifecycle_write_failed", str(error))
    if name != command or name in {CREATE_ASSET, EDIT_ASSET}:
        receipt = compatibility_receipt(name, command, args, value["source"])
        value = {**receipt, "publication": value["publication"]}
    return {"result": {"value": value, "text": None}}


def _archive_many(
    arguments, socket, binding, instance, database_grant, complete
):
    targets = arguments["targets"]
    if (
        set(arguments) != {"targets"}
        or not isinstance(targets, list)
        or not targets
    ):
        return failure(
            "tool_input_invalid", "Supply exact SPEC Draft references"
        )
    selected = set()
    for row in targets:
        if (
            not isinstance(row, list)
            or len(row) != 2
            or not isinstance(row[0], str)
            or type(row[1]) is not int
            or row[1] < 1
            or not re.fullmatch(rf"[A-Z]+-S-[0-9]+@{row[1]}-draft", row[0])
            or row[0] in selected
        ):
            return failure(
                "tool_input_invalid", "Supply distinct Draft references"
            )
        selected.add(row[0])
    results = []
    for ref, version in targets:
        reply = invoke_sync(
            "atom_lifecycle_archive",
            {"target": {"ref_id": ref, "version": version}},
            socket,
            binding,
            instance,
            database_grant=database_grant,
            complete=complete,
        )
        value = reply.get("result", {}).get("value")
        action = value or {"status": "failed", "errors": [reply["error"]]}
        results.append({"sourceRef": ref, **action})
    status = (
        "completed"
        if all(item["status"] == "completed" for item in results)
        else "failed"
    )
    return {
        "result": {
            "value": {"status": status, "results": results},
            "text": None,
        }
    }


def _request(name, arguments):
    command, args = (
        (name, arguments) if name in _TOOLS else translate(name, arguments)
    )
    if command in _TOOLS:
        args = (
            _TOOLS[command][0]
            .model_validate(args)
            .model_dump(exclude_unset=True, by_alias=True)
        )
    return command, args


def _execute(
    name, args, socket, binding, instance, database_grant, record_effect
):
    database_connection = {
        "socket": socket,
        "instance": instance,
        **(
            {"credential": database_grant}
            if database_grant is not None
            else {}
        ),
        **({"typed": True} if record_effect is not None else {}),
        "timeout": runtime_timeout("request"),
        "validate": partial(
            validate_candidate, timeout=runtime_timeout("lifecycle")
        ),
    }
    receipt, generation = _run_tool(
        name,
        binding,
        database_connection,
        {
            **args,
            "read_mode": "database"
            if record_effect is not None
            else atom_lifecycle_read_mode(),
        },
        record_effect,
    )
    return {
        "status": "completed",
        "source": receipt,
        "publication": {
            "state": "pending",
            "input_generation": generation,
        },
    }


def _run_tool(name, binding, database_connection, args, record_effect):
    instance = database_connection["instance"]
    effect_options = (
        {"record_effect": record_effect} if record_effect is not None else {}
    )
    if name == CHANGE:
        return run_change_status(
            binding,
            database_connection,
            args,
            open_database=open_lifecycle_database,
            write_grant=_write_grant(binding, instance, "change_status"),
            **effect_options,
        )
    draft, generation = run_create_update(
        binding,
        database_connection,
        args,
        edit_asset=name == EDIT_ASSET,
        open_database=open_lifecycle_database,
        write_grant=_write_grant(binding, instance, "create_update"),
        **effect_options,
    )
    if name != CREATE_ASSET:
        return draft, generation
    try:
        return run_change_status(
            binding,
            database_connection,
            {
                "atom_id": draft["ref_id"],
                "target_status": "active",
                "read_mode": args["read_mode"],
            },
            open_database=open_lifecycle_database,
            write_grant=_write_grant(binding, instance, "change_status"),
            **effect_options,
        )
    except (RuntimeError, OSError, ValueError) as error:
        raise RuntimeError(
            f"Asset Draft {draft['ref_id']} was saved. Publication failed: {error}"
        ) from error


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
