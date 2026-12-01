"""Resolve captured calls against the admitted Project Structure."""

from collections import Counter, defaultdict
from collections.abc import Mapping
from hashlib import sha256
import json

from .source_call_sites import python_call_sites
from .stg_call_boundaries import (
    _component,
    _declares_client,
    _interfaces,
    _servers,
)


def _runtime(ownership, component):
    while component is not None:
        boundaries = component["fields"].get("boundaries") or {}
        process = boundaries.get("process") or {}
        if process.get("runtime") is True:
            return component["id"]
        if host := process.get("host"):
            return host
        component = ownership.entries.get(component["parent"])
    return None


def _transport(name):
    if name in {"stdio", "json_lines", "unix_socket"}:
        return "ipc"
    return name


def _routes(declaration):
    routes = declaration.get("routes") or {}
    for key, value in routes.items() if isinstance(routes, Mapping) else ():
        for entry in (key, value):
            if isinstance(entry, str) and " /" in entry:
                yield entry
    if declaration.get("method") and declaration.get("path"):
        yield f"{declaration['method']} {declaration['path']}"


def _server_targets(declaration):
    transport = _transport(declaration.get("transport"))
    if transport == "http":
        yield from (("http", route) for route in _routes(declaration))
    elif transport in {"cli", "ipc"}:
        if module := declaration.get("module"):
            yield transport, module
            if transport == "cli" and "operations" in declaration:
                yield "ipc", module
        if transport == "cli" and (path := declaration.get("path")):
            yield transport, path


def _named_servers(ownership):
    servers = defaultdict(set)
    if ownership is None:
        return servers
    for component in ownership.entries.values():
        if component["kind"] != "component":
            continue
        declarations = _interfaces(component, "server")
        if isinstance(declarations, Mapping):
            for interface, declaration in declarations.items():
                if isinstance(declaration, Mapping):
                    for target in _server_targets(declaration):
                        servers[target].add((component["id"], interface))
    return servers


def _named_target(servers, transport, evidence, ownership, caller):
    candidates = servers[transport, evidence]
    if caller is not None and transport == "http" and len(candidates) > 1:
        declared = {
            (component, interface)
            for component, interface in candidates
            if _declares_client(caller, component, interface, transport)
        }
        candidates = declared
    if len(candidates) == 1:
        ((component, interface),) = candidates
        return (
            f"interface:{component}.{interface}",
            ownership.entries[component],
            interface,
        )
    return None, None, None


def _code_target(target, units, ownership):
    if target is None or ownership is None:
        return target, None, None
    _, module, _, name, *_ = units[target]
    path = module.removeprefix("module:")
    provider = _component(ownership, path)
    matches = _servers(provider, path, name) if provider is not None else ()
    return target, provider, matches[0] if len(matches) == 1 else None


def _site_key(path, line, column, end_line, end_column):
    location = json.dumps([path, line, column, end_line, end_column])
    return "call:" + sha256(location.encode()).hexdigest()


def project_call_sites(python, units, calls, ownership, *, web_sites=()):
    unit_index = {row[0]: row for row in units}
    definitions = defaultdict(dict)
    targets = defaultdict(set)
    for key, module, _, _, line, column in units:
        definitions[module.removeprefix("module:")][line, column] = key
    for source, target, line, column in calls:
        targets[source, line, column].add(target)
    servers = _named_servers(ownership)
    by_path = defaultdict(list)
    for path, source in python.items():
        by_path[path] = python_call_sites(path, source, definitions[path])
    for path, *site in web_sites:
        by_path[path].append(site)
    rows = []
    for path, sites in by_path.items():
        caller = _component(ownership, path) if ownership is not None else None
        caller_runtime = _runtime(ownership, caller)
        coordinates = Counter(
            (source, line, col) for source, line, col, *_ in sites
        )
        for (
            source,
            line,
            column,
            end_line,
            end_column,
            written,
            transport,
            evidence,
        ) in sites:
            key = (source, line, column)
            known = targets[key]
            target = (
                next(iter(known))
                if len(known) == coordinates[key] == 1
                else None
            )
            if transport == "in_process":
                target, provider, interface = _code_target(
                    target, unit_index, ownership
                )
            else:
                target, provider, interface = _named_target(
                    servers, transport, evidence, ownership, caller
                )
            rows.append(
                (
                    _site_key(path, line, column, end_line, end_column),
                    source,
                    target,
                    path,
                    line,
                    column,
                    written,
                    transport,
                    "resolved" if target is not None else "unresolved",
                    caller["id"] if caller else None,
                    caller_runtime,
                    provider["id"] if provider else None,
                    _runtime(ownership, provider),
                    interface,
                )
            )
    return sorted(rows)
