"""Admit Projects for the Console through the Model Runtime."""

import atexit
from dataclasses import asdict

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import NativeProjectSelection  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.project__shared import (
    ProjectSelectionError,
    mcp_tool_blacklist,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    AdmissionClient,
)

_admit_project = AdmissionClient()
atexit.register(_admit_project.close)


def stop_project_admission():
    """Fence and settle this launch's owned Project admission exchange."""
    _admit_project.stop()


def select_runtime_project(
    project_root, control_root=None, *, instance_id=None, host_root=None
):
    "Select the active Manifest and validate any transported host identity."
    try:
        binding = _admit_project(
            project_root,
            control_root,
            instance_id=instance_id,
            host_root=host_root,
        )
    except ValueError as error:
        raise ProjectSelectionError(str(error)) from error
    fields = asdict(binding)
    del fields["tool_blacklist"], fields["release_workflows_enabled"]
    return NativeProjectSelection(**fields)


def project_tool_policy(parameters):
    """Return the Project's exclusions and release Tool activation."""
    blacklist = tuple(sorted(mcp_tool_blacklist(parameters)))
    releases = (
        parameters.get("project_mcp", {}).get("release_workflows_enabled")
        is True
    )
    return blacklist, releases


def pinned_project(binding):
    selection = select_runtime_project(
        binding.project_root,
        binding.control_root,
        instance_id=binding.instance_id,
        host_root=binding.host_project_root,
    )
    if selection.manifest_sha256 != binding.manifest_sha256:
        raise ValueError("Project binding changed")
    return selection
