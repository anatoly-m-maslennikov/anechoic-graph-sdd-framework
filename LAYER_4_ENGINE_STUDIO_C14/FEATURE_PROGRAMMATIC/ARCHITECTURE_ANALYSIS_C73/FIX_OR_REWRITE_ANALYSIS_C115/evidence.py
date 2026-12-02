"""Summarize captured Realization Graph facts for one source scope."""

from collections import defaultdict
from pathlib import PurePosixPath


def _under(path, scope):
    return path is not None and PurePosixPath(path).is_relative_to(scope)


def _modules(graph, scope):
    measured = {
        path: (population, size)
        for kind, _, path, population, size, *_ in graph["analysis_code"]
        if kind == "Component"
    }
    modules = {
        key: PurePosixPath(path)
        for key, kind, _, path, status, *_ in graph["nodes"]
        if kind == "module"
        and _under(path, scope)
        and status == "parsed"
        and path in measured
        and measured[path][0] == "implementation"
    }
    if not modules:
        raise ValueError("Scope has no measured implementation modules")
    return modules, sum(measured[path.as_posix()][1] for path in modules.values())


def _calls(graph, modules):
    units = {}
    for key, module, _, name, *_ in graph["code_units"]:
        if module in modules:
            units[key] = (modules[module], name)
    incoming = [
        (caller, callee)
        for caller, callee, *_ in graph["code_unit_calls"]
        if callee in units and caller not in units
    ]
    return units, incoming


def _map_lines(scope, units, entries, modules):
    groups = defaultdict(dict)
    for key, (path, name) in units.items():
        if key in entries or not name.split(".")[-1].startswith("_"):
            names = groups[path.parent.relative_to(scope).as_posix()]
            names[name] = names.get(name, False) or key in entries
    for path in modules.values():
        folder = path.parent.relative_to(scope).as_posix()
        if folder not in groups:
            groups[folder][path.name] = False
    for folder, names in sorted(
        groups.items(), key=lambda group: (not any(group[1].values()), group[0])
    ):
        ranked = sorted(names, key=lambda name: (not names[name], name))
        suffix = ", …" if len(ranked) > 5 else ""
        yield f"{folder}/: {', '.join(ranked[:5])}{suffix}".rstrip()


def _code_map(scope, units, entries, modules):
    lines = []
    used = 0
    marker = "… more directories"
    for line in _map_lines(scope, units, entries, modules):
        if used + len(line) + len(marker) + 2 > 2_000:
            lines.append(marker)
            break
        lines.append(line)
        used += len(line) + 1
    return "\n".join(lines)


def scope_evidence(graph, scope):
    """Measure implementation modules and their resolved evidence."""
    path = PurePosixPath(scope)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Use a Project-relative scope")
    modules, size = _modules(graph, path)
    units, incoming = _calls(graph, modules)
    packages = {
        key
        for key, kind, _, name, *_, package_type in graph["nodes"]
        if kind == "package" and _under(name, path) and package_type != "Test Package"
    }
    occurrences = [
        (target, status)
        for _, source, target, _, _, _, status, type_only in graph["occurrences"]
        if source in modules and not type_only
    ]
    boundary = modules.keys() | packages
    metrics = {
        "implementation_modules": len(modules),
        "implementation_bytes": size,
        "code_units": len(units),
        "incoming_resolved_call_sites": len(incoming),
        "incoming_resolved_callers": len({caller for caller, _ in incoming}),
        "outbound_import_sites": sum(
            target is not None and target not in boundary for target, _ in occurrences
        ),
        "unresolved_import_sites": sum(
            status == "unresolved" for _, status in occurrences
        ),
        "linked_test_packages": sorted(
            {test for test, target in graph["test_edges"] if target in packages}
        ),
        "spec_bindings": sorted(
            {pin for package, pin in graph["analysis_bindings"] if package in packages}
        ),
        "read_issues": [item for item in graph["read_issues"] if _under(item[0], path)],
        "parse_issues": sorted(
            name
            for _, kind, _, name, status, *_ in graph["nodes"]
            if kind == "module" and status == "parse_error" and _under(name, path)
        ),
    }
    entries = {callee for _, callee in incoming}
    return metrics, _code_map(path, units, entries, modules)
