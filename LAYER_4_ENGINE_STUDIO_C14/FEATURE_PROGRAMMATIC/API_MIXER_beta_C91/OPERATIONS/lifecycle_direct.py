"""Compose the new Atom Tools with the L0 read-only Project catalog."""

import asyncio
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_READER.atom_file_reader__pub import (
    AtomFileReader,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.atom_file_writer__pub import (
    AtomFileWriter,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CHANGE_ATOM_STATUS.change_atom_status__pub import (
    change_atom_status,
)
from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CREATE_UPDATE_ATOM.create_update_atom__pub import (
    create_update_atom,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.database_reader__pub import (
    DatabaseReader,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub import (
    KernelRead,
    KernelReadError,
)
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.lifecycle_catalog__pub import (
    component_directory,
    find_atom_path,
    read_catalog,
)
from runtime_settings_CS7.runtime_settings_CS7__public import (
    atom_lifecycle_read_mode,
    runtime_timeout,
)

from ..CORE.CORE__shared import failure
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


async def invoke(name, arguments, database_socket, binding, instance_id):
    if database_socket is None or binding is None:
        return failure(
            "workbench_unavailable", "Admitted Project catalog is unavailable"
        )
    try:
        model = _TOOLS[name][0]
        args = model.model_validate(arguments).model_dump(
            exclude_unset=True, by_alias=True
        )
    except KeyError, TypeError, ValueError:
        return failure(
            "tool_input_invalid", "Invalid Atom lifecycle arguments"
        )
    try:
        value = await asyncio.to_thread(
            _execute, name, args, database_socket, binding, instance_id
        )
    except KernelReadError as error:
        return failure("workbench_unavailable", str(error))
    except (TypeError, ValueError, FileExistsError) as error:
        return failure("tool_input_invalid", str(error))
    except (OSError, RuntimeError) as error:
        return failure("lifecycle_write_failed", str(error))
    return {"result": {"value": value, "text": None}}


def _execute(name, args, socket, binding, instance):
    kernel = KernelRead(socket, instance, timeout=runtime_timeout("request"))
    catalog = read_catalog(kernel)
    if (
        catalog.components.get("C00", {}).get("sha256")
        != binding["manifest_sha256"]
    ):
        raise KernelReadError(
            "Project Manifest changed before the lifecycle check"
        )
    root = Path(binding["root"])
    control = Path(binding["control_root"])
    parameters = (
        catalog.structure["project"].get("parameters", {}).get("project", {})
    )
    layout = parameters.get("folder_layout", {}).get("active_spec_by_tier", {})
    reader = AtomFileReader(root, binding["project_prefix"])
    writer = AtomFileWriter(
        root, control, tier_one=layout.get("1", "01_TIER_1_ARCHITECTURE")
    )
    database = DatabaseReader(
        lambda *selection: (
            lambda header, content: validate_candidate(
                catalog.model,
                header,
                content,
                timeout=runtime_timeout("lifecycle"),
            )
        ),
        lambda owner: component_directory(catalog, control, owner),
        lambda reference: find_atom_path(
            kernel, catalog.generation, control, reference
        ),
    )
    tool = create_update_atom if name == CREATE else change_atom_status
    receipt = tool(
        reader, writer, database, read_mode=atom_lifecycle_read_mode(), **args
    )
    return {
        "status": "completed",
        "source": receipt,
        "publication": {
            "state": "pending",
            "input_generation": catalog.generation,
        },
    }
