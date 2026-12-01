"""Report policy decisions for the published Call Site row format."""

from collections import Counter
from collections.abc import Mapping
import json
from pathlib import PurePosixPath
import sys

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    formal_spec_request,
)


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


def _runtime_denials(components, calls):
    if not calls:
        return {}
    layout = {
        identity: {
            "parent": record.parent,
            "fields": {"boundaries": record.fields.get("boundaries")},
        }
        for identity, record in components.items()
    }
    ordered = sorted(calls)
    reply = formal_spec_request(
        "audit_runtime_calls",
        components=json.loads(json.dumps(layout, default=dict)),
        calls=ordered,
    )
    reasons = reply.get("denials")
    if (
        not isinstance(reasons, list)
        or len(reasons) != len(ordered)
        or any(
            item is not None and not isinstance(item, str) for item in reasons
        )
    ):
        raise ValueError("Invalid Runtime call audit response")
    return dict(zip(ordered, reasons, strict=True))


def _runtime_site(row):
    source, target = row[10], row[12]
    return source is not None and target is not None and source != target


def _component_site(row):
    return (
        row[7] == "in_process"
        and row[9] is not None
        and row[11] is not None
        and row[9] != row[11]
        and not any(
            part.endswith("__tests")
            for part in PurePosixPath(row[3]).parts[:-1]
        )
    )


def _site_reason(components, denials, row):
    caller, provider, interface = row[9], row[11], row[13]
    if _runtime_site(row):
        if interface is None:
            return (
                f"{caller} to {provider} has no unique named Runtime interface"
            )
        return denials[caller, provider, interface]
    if not _declares_client(
        {"fields": components[caller].fields}, provider, interface
    ):
        return (
            f"{caller} lacks a client declaration for {provider}.{interface}"
        )
    return None


def report_call_boundaries(components, sites):
    resolved = [row for row in sites if row[8] == "resolved"]
    runtimes = [row for row in resolved if _runtime_site(row)]
    component_sites = [
        row
        for row in resolved
        if not _runtime_site(row) and _component_site(row)
    ]
    denials = _runtime_denials(
        components,
        {
            (row[9], row[11], row[13])
            for row in runtimes
            if row[13] is not None
        },
    )
    checks = [
        *runtimes,
        *(row for row in component_sites if row[13] is not None),
    ]
    denied = 0
    for row in checks:
        if reason := _site_reason(components, denials, row):
            path, line, column = row[3:6]
            print(f"{path}:{line}:{column + 1}: {reason}", file=sys.stderr)
            denied += 1
    unnamed = sum(row[13] is None for row in component_sites)
    print(
        f"Call boundaries: {len(checks) - denied} allowed, {denied} denied, "
        f"{unnamed} without a unique in-process interface",
        file=sys.stderr,
    )
    _report_unresolved(sites)
    return int(bool(denied))


def _report_unresolved(sites):
    unresolved = Counter(row[7] for row in sites if row[8] == "unresolved")
    counts = ", ".join(
        f"{count} {transport}"
        for transport, count in sorted(unresolved.items())
    )
    print(
        f"Call Sites: {sum(unresolved.values())} unresolved ({counts})",
        file=sys.stderr,
    )
