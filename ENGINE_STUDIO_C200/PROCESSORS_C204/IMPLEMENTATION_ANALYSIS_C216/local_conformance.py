"""Check pinned Python realization without importing or executing project code."""

import ast
import hashlib
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from typing import cast

from ARCHITECTURE_C215.formal_spec_engine__shared import RejectedSpec


def _relative(value):
    path = PurePosixPath(value)
    if not path.parts or path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Expected a Project-relative source path: {value}")
    return path


def _owner(path, folders):
    enclosing = [
        (len(folder.parts), component)
        for folder, component in folders
        if path.is_relative_to(folder)
    ]
    if not enclosing:
        return None
    depth = max(length for length, _ in enclosing)
    owners = [component for length, component in enclosing if length == depth]
    return owners[0] if len(owners) == 1 else None


def _units(body, parent=""):
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield parent + node.name, node
        elif isinstance(node, ast.ClassDef):
            yield from _units(node.body, parent + node.name + ".")


def _import_names(statement):
    for alias in statement.names:
        if isinstance(statement, ast.ImportFrom):
            local = alias.asname or alias.name
            target = (
                f"{statement.module}.{alias.name}"
                if statement.module and not statement.level
                else None
            )
        else:
            local = alias.asname or alias.name.split(".")[0]
            target = alias.name
        yield local, target


def _collect_import_bindings(node, top_level, imports, shadowed):
    for alias, (local, target) in zip(
        node.names, _import_names(node), strict=True
    ):
        if local == "*":
            return False
        if top_level:
            if isinstance(node, ast.Import) and alias.asname is None:
                target = local
            imports[local].append(target)
        else:
            shadowed[local] += 1
    return True


def _shadowed_name(node):
    if isinstance(node, ast.Name) and isinstance(
        node.ctx, (ast.Store, ast.Del)
    ):
        return node.id
    if isinstance(node, ast.Attribute) and isinstance(
        node.ctx, (ast.Store, ast.Del)
    ):
        owner = node.value
        while isinstance(owner, ast.Attribute):
            owner = owner.value
        if isinstance(owner, ast.Name):
            return owner.id
    if isinstance(node, ast.arg):
        return node.arg
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return node.name
    if isinstance(node, ast.MatchMapping) and node.rest:
        return node.rest
    if (
        isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar))
        and node.name
    ):
        return node.name
    return None


def _bindings(tree, module):
    imports = defaultdict(list)
    top = {
        id(statement)
        for statement in tree.body
        if isinstance(statement, (ast.Import, ast.ImportFrom))
    }
    shadowed = Counter()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if not _collect_import_bindings(
                node, id(node) in top, imports, shadowed
            ):
                return {}
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            shadowed.update(node.names)
        elif (name := _shadowed_name(node)) is not None:
            shadowed[name] += 1
    result = {
        local: values[0]
        for local, values in imports.items()
        if len(values) == 1 and not shadowed[local]
    }
    for node in tree.body:
        if (
            isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            )
            and shadowed[node.name] == 1
            and node.name not in imports
        ):
            result[node.name] = f"{module}.{node.name}"
    return result


def _call_target(expression, bindings):
    if isinstance(expression, ast.Name):
        return bindings.get(expression.id)
    if isinstance(expression, ast.Attribute) and (
        parent := _call_target(expression.value, bindings)
    ):
        return f"{parent}.{expression.attr}"
    return None


def _sites(tree, unit, module):
    bindings = _bindings(tree, module)
    nested = [
        node
        for node in ast.walk(unit)
        if node is not unit
        and isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda),
        )
    ]
    imports = [
        statement
        for statement in tree.body
        if isinstance(statement, (ast.Import, ast.ImportFrom))
    ]
    for statement in [*imports, *ast.walk(unit)]:
        if isinstance(statement, (ast.Import, ast.ImportFrom)):
            for alias, (_, target) in zip(
                statement.names, _import_names(statement), strict=True
            ):
                yield "import", alias, target
        elif isinstance(statement, ast.Call):
            inside_nested = any(
                node.lineno <= statement.lineno <= cast(int, node.end_lineno)
                for node in nested
            )
            yield (
                "call",
                statement,
                None
                if inside_nested
                else _call_target(statement.func, bindings),
            )


def _record_required_scope(required, endpoints, binding_counts, record):
    if not required:
        record(
            {"endpoint_id": None, "path": None, "unit": None},
            "unverified",
            "No Endpoints in the required realization scope",
            kind="binding",
        )
    for identifier in required:
        if identifier not in endpoints:
            reason = (
                "Required Endpoint is missing from the published Structure"
            )
        elif not binding_counts[identifier]:
            reason = "Required Endpoint has no source binding"
        elif binding_counts[identifier] > 1:
            reason = "Required Endpoint has multiple source bindings"
        else:
            continue
        record(
            {"endpoint_id": identifier, "path": None, "unit": None},
            "unverified",
            reason,
            kind="binding",
        )


def _load_bound_units(root, folders, endpoints, bindings, locations, record):
    units = defaultdict(list)
    files = {}
    for binding in bindings:
        endpoint = endpoints.get(binding["endpoint_id"])
        path = _relative(binding["path"])
        source_path = (root / path).resolve()
        module_path = "/".join(binding["module"].split("."))
        if (
            endpoint is None
            or _owner(path, folders) != endpoint["owner"]
            or locations[(binding["path"], binding["unit"])] != 1
            or path.as_posix()
            not in {module_path + ".py", module_path + "/__init__.py"}
            or not source_path.is_relative_to(root)
            or source_path != root / path
        ):
            record(
                binding,
                "unverified",
                "Endpoint, unique Code Unit, or Component ownership cannot be bound",
            )
            continue
        try:
            if path not in files:
                data = source_path.read_bytes()
                files[path] = (
                    hashlib.sha256(data).hexdigest(),
                    ast.parse(data, filename=path.as_posix()),
                )
        except (OSError, SyntaxError, ValueError) as issue:
            record(binding, "unverified", str(issue))
            continue
        pin, tree = files[path]
        matches = [
            node for name, node in _units(tree.body) if name == binding["unit"]
        ]
        if pin != binding["sha256"] or len(matches) != 1:
            record(
                binding,
                "unverified",
                "Source hash changed or Code Unit does not resolve uniquely",
            )
            continue
        units[f"{binding['module']}.{binding['unit']}"].append(
            (binding, endpoint, tree, matches[0])
        )

    return units, files


def _check_bound_unit_sites(
    bound_unit,
    units,
    specs,
    known_modules,
    exports,
    compiler,
    principals,
    record,
):
    binding, endpoint, tree, unit = bound_unit
    identifier = binding["endpoint_id"]
    for kind, node, target in _sites(tree, unit, binding["module"]):
        site = {
            "kind": kind,
            "line": node.lineno,
            "column": node.col_offset,
            "target": target,
        }
        if target is None:
            record(
                binding, "unverified", "Static target is unresolved", **site
            )
            continue
        try:
            if kind == "call":
                provider = units.get(target, [])
                if (
                    len(provider) != 1
                    or provider[0][0]["endpoint_id"] not in specs
                ):
                    record(
                        binding,
                        "unverified",
                        "No unique checked Endpoint for this call",
                        **site,
                    )
                    continue
                compiler.check_call(
                    identifier,
                    provider[0][0]["endpoint_id"],
                    principals[endpoint["owner"]],
                )
            else:
                module = (
                    target
                    if target in known_modules
                    else target.rpartition(".")[0]
                )
                if module not in known_modules:
                    record(
                        binding,
                        "unverified",
                        "Import provider is outside the bound sources",
                        **site,
                    )
                    continue
                compiler.check_import(
                    identifier,
                    target,
                    known_modules[module],
                    exports,
                    principals,
                )
        except RejectedSpec as issue:
            record(binding, "violation", str(issue), **site)
        else:
            record(
                binding,
                "admitted",
                "Checked against the Endpoint Contract",
                **site,
            )


def check_spec_bind(
    source_root,
    component_folders,
    endpoints,
    bindings,
    specs,
    exports,
    compiler,
    principals,
    *,
    required_endpoints=None,
):
    """Return source coordinates and verdicts from actual captured sites and checked Contracts."""
    root = Path(source_root).resolve(strict=True)
    folders = [
        (_relative(path), component)
        for component, path in component_folders.items()
    ]
    locations = Counter((item["path"], item["unit"]) for item in bindings)
    binding_counts = Counter(item["endpoint_id"] for item in bindings)
    required = sorted(
        endpoints if required_endpoints is None else set(required_endpoints)
    )
    bound = {}
    findings = []

    def record(binding, status, reason, **site):
        findings.append(
            {
                "endpoint_id": binding["endpoint_id"],
                "path": binding["path"],
                "unit": binding["unit"],
                "status": status,
                "reason": reason,
                **site,
            }
        )

    _record_required_scope(required, endpoints, binding_counts, record)
    units, files = _load_bound_units(
        root, folders, endpoints, bindings, locations, record
    )
    known_modules = {
        binding["module"]: endpoint["owner"]
        for matches in units.values()
        for binding, endpoint, _, _ in matches
    }
    for matches in units.values():
        for bound_unit in matches:
            binding = bound_unit[0]
            identifier = binding["endpoint_id"]
            spec = specs.get(identifier)
            if spec is None:
                record(binding, "unverified", "Formal Spec was skipped")
                continue
            if len(matches) != 1:
                record(
                    binding,
                    "unverified",
                    "Qualified Code Unit has multiple Endpoint bindings",
                )
                continue
            if binding_counts[identifier] == 1 and identifier in required:
                bound[identifier] = {
                    key: binding[key]
                    for key in ("path", "module", "unit", "sha256")
                }
            _check_bound_unit_sites(
                bound_unit,
                units,
                specs,
                known_modules,
                exports,
                compiler,
                principals,
                record,
            )
    return {
        "required_endpoints": required,
        "bound_endpoints": bound,
        "sources": {str(path): pin for path, (pin, _) in files.items()},
        "findings": findings,
    }
