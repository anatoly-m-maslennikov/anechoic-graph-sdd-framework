"""Check resolved calls to named in-process Component interfaces."""

from collections.abc import Mapping
from pathlib import PurePosixPath
import sys


def _component(ownership, path):
    owner = ownership.owner(path)
    while owner is not None and owner["kind"] != "component":
        owner = ownership.entries.get(owner["parent"])
    return owner


def _interfaces(component, side):
    boundaries = component["fields"].get("boundaries") or {}
    io = boundaries.get("io") or {}
    return io.get(side) if isinstance(io, Mapping) else None


def _servers(component, path, name):
    relative = PurePosixPath(path).relative_to(component["path"])
    entry = ".".join((*relative.with_suffix("").parts, name))
    servers = _interfaces(component, "server")
    if not isinstance(servers, Mapping):
        return ()
    return tuple(
        interface
        for interface, declaration in servers.items()
        if isinstance(declaration, Mapping)
        and declaration.get("transport") == "in_process"
        and declaration.get("entry") == entry
    )


def _declares_client(component, provider, interface, transport="in_process"):
    clients = _interfaces(component, "client")
    if isinstance(clients, Mapping):
        declarations = clients.items()
    elif isinstance(clients, (list, tuple)):
        declarations = ((None, client) for client in clients)
    else:
        return False
    return any(
        isinstance(client, Mapping)
        and client.get("component") == provider
        and client.get("interface", name) == interface
        and client.get("transport", transport) == transport
        for name, client in declarations
    )


def _indexed_units(ownership, units):
    indexed = {}
    for key, module, _, name, *_ in units:
        path = module.removeprefix("module:")
        component = _component(ownership, path)
        if component is not None:
            indexed[key] = path, component, _servers(component, path, name)
    return indexed


def report_call_boundaries(ownership, units, calls):
    indexed = _indexed_units(ownership, units)
    allowed = denied = unresolved = 0
    for source, target, line, column in calls:
        if source not in indexed or target not in indexed:
            continue
        path, caller, _ = indexed[source]
        _, provider, interfaces = indexed[target]
        if caller["id"] == provider["id"] or any(
            part.endswith("__tests") for part in PurePosixPath(path).parts[:-1]
        ):
            continue
        if len(interfaces) != 1:
            unresolved += 1
            continue
        (interface,) = interfaces
        if _declares_client(caller, provider["id"], interface):
            allowed += 1
            continue
        print(
            f"{path}:{line}:{column + 1}: {caller['id']} lacks a client "
            f"declaration for {provider['id']}.{interface}",
            file=sys.stderr,
        )
        denied += 1
    print(
        f"Call boundaries: {allowed} allowed, {denied} denied, "
        f"{unresolved} without a unique in-process interface",
        file=sys.stderr,
    )
    return int(bool(denied))
