"""Validate references between declared Runtime owners and interfaces."""

from collections.abc import Mapping


def _boundaries(component):
    return component["fields"].get("boundaries") or {}


def _process(component):
    process = _boundaries(component).get("process")
    return process if isinstance(process, Mapping) else {}


def _owner(component_id, components):
    seen = set()
    while component_id in components:
        if component_id in seen:
            raise ValueError(f"Component parent cycle: {component_id}")
        seen.add(component_id)
        component = components[component_id]
        process = _process(component)
        if process.get("runtime") is True:
            return component_id
        if "host" in process:
            return process["host"]
        component_id = component["parent"]
    return None


def _interfaces(component, side):
    io = _boundaries(component).get("io")
    return io.get(side) if isinstance(io, Mapping) else None


def _serves(component, interface):
    served = _interfaces(component, "server")
    return isinstance(served, Mapping) and interface in served


def _uses(component, provider, interface):
    clients = _interfaces(component, "client")
    if isinstance(clients, Mapping):
        declarations = clients.items()
    elif isinstance(clients, (list, tuple)):
        declarations = enumerate(clients)
    else:
        return False
    return any(
        isinstance(client, Mapping)
        and client.get("component") == provider
        and client.get("interface", name) == interface
        for name, client in declarations
    )


def runtime_call_denial(components, caller, provider, interface):
    """Return the reason to deny a resolved call, or None when allowed.

    The Call Graph supplies Component IDs and the named provider interface.
    Transport, route and outcome checks remain with the interface contract.
    """
    source = _owner(caller, components)
    target = _owner(provider, components)
    if source is None or target is None:
        return "missing Runtime owner"
    if not _serves(components[provider], interface):
        return f"undeclared server interface {provider}.{interface}"
    if not _uses(components[caller], provider, interface):
        return (
            f"undeclared client interface {caller} to {provider}.{interface}"
        )
    if (
        source != target
        and components[source]["parent"] == components[target]["parent"]
    ):
        source_process = _process(components[source])
        source_rank = source_process.get("layer", 0)
        target_rank = _process(components[target]).get("layer", 0)
        if target_rank > source_rank or (
            target_rank == source_rank
            and source_process.get("peer_access") == "peer-closed"
        ):
            return f"sibling Runtime call rank: {source} L{source_rank} to {target} L{target_rank}"
    return None


def audit_runtime_calls(components, calls):
    if not isinstance(components, dict) or not isinstance(calls, list):
        raise ValueError("Runtime call audit requires Components and calls")
    for call in calls:
        if not isinstance(call, list) or len(call) != 3 or not _names(call):
            raise ValueError(
                "Runtime call audit requires caller, provider and interface"
            )
    return {
        "denials": [
            runtime_call_denial(components, caller, provider, interface)
            for caller, provider, interface in calls
        ]
    }


def _names(value):
    return isinstance(value, (list, tuple)) and all(
        isinstance(name, str) and name.strip() for name in value
    )


def _validate_entries(runtime, process, components):
    component = components[runtime]
    source = component["source_path"]
    entries = process.get("entry_points")
    if not entries or not _names(entries) or len(entries) != len(set(entries)):
        raise ValueError(f"{source}: invalid Runtime entry points")

    for entry in entries:
        owner, separator, interface = entry.partition(".")
        if not separator:
            owner, interface = runtime, entry
        if _owner(owner, components) != runtime:
            raise ValueError(f"{source}: Runtime does not own {entry}")
        if not _serves(components[owner], interface):
            raise ValueError(
                f"{source}: Runtime entry point is undeclared: {entry}"
            )

    state = _boundaries(component).get("state")
    if state is not None and (
        not isinstance(state, Mapping)
        or any(
            key in state and not _names(state[key])
            for key in ("reads", "writes")
        )
    ):
        raise ValueError(f"{source}: invalid Runtime state declaration")


def validate_runtime_layout(components):
    """Verify authored host references and entry points within one Structure."""
    runtimes = {
        component_id: process
        for component_id, component in components.items()
        if (process := _process(component)).get("runtime") is True
    }
    for component_id, component in components.items():
        process = _process(component)
        if "host" not in process:
            continue
        host = process["host"]
        if (
            component_id in runtimes
            or not isinstance(host, str)
            or host not in runtimes
        ):
            raise ValueError(
                f"{component['source_path']}: invalid Runtime host"
            )

    for runtime, process in runtimes.items():
        _validate_entries(runtime, process, components)
