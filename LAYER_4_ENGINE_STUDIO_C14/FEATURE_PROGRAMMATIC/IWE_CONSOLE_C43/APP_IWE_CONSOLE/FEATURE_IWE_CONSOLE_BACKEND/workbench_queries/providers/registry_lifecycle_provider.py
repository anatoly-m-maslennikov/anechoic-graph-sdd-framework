"""Route the two Atom Lifecycle Tools through the bound Backend."""

from mcp import types

from FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared import (
    descriptors,
    invoke,
)
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    ExplicitBlockingRuntimeFailure,
)


LIFECYCLE_TOOL_NAMES = frozenset(descriptors())


class NativeLifecycleProvider:
    def __init__(self, gateway):
        selected = gateway.selection
        self.socket = getattr(gateway._native_query, "database_socket", None)
        self.instance_id = selected.instance_id
        self.binding = {
            "root": str(selected.root),
            "control_root": str(selected.control_root),
            "project_prefix": selected.project_prefix,
            "manifest_path": str(selected.manifest_path),
            "manifest_sha256": selected.manifest_sha256,
        }

    async def call(self, name, arguments):
        reply = await invoke(
            name,
            arguments,
            self.socket,
            self.binding,
            self.instance_id,
            current=True,
        )
        fault = reply.get("error")
        if fault is not None:
            raise ExplicitBlockingRuntimeFailure(
                fault["code"], fault["message"]
            )
        return reply["result"]["value"]

    async def close(self):
        pass


def create_provider(_root, gateway):
    return NativeLifecycleProvider(gateway)


def tool_descriptors():
    return tuple(
        types.Tool.model_validate(descriptor)
        for descriptor in descriptors().values()
    )
