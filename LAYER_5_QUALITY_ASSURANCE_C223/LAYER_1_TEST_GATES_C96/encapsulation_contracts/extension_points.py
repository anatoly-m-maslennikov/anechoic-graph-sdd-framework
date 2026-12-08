"""Enforce declared extension points on resolved base classes."""

from .contract_symbols import python
from .declared_interfaces import issue


def _methods(unit):
    return {
        node.name: node
        for node in unit.node.body
        if isinstance(node, python.FUNCTIONS)
    }


def _inherits(symbols, child, target, seen):
    if child.identity in seen:
        return False
    seen.add(child.identity)
    unknown = False
    for base in child.node.bases:
        identity = symbols.type(child.path, base)
        if identity == target:
            return True
        unit = symbols.by_identity.get(identity)
        if unit is None or unit.kind != "class":
            unknown = unknown or symbols.standard_name(
                child.path, base
            ) not in {"object", "builtins.object"}
        else:
            inherited = _inherits(symbols, unit, target, seen)
            if inherited:
                return True
            unknown = unknown or inherited is None
    return None if unknown else False


def extension_points(symbols, contract):
    classes = [
        unit for unit in symbols.by_identity.values() if unit.kind == "class"
    ]
    for declaration in contract.extensions:
        base = symbols.get(declaration.base)
        if base.kind != "class":
            raise ValueError(f"extension base {base.name} must be a class")
        sealed = _methods(base).keys() - set(declaration.hooks)
        for child in classes:
            methods = _methods(child)
            candidates = methods.keys() & sealed
            if child.identity == base.identity or not candidates:
                continue
            inherited = _inherits(symbols, child, base.identity, set())
            if inherited is None:
                yield issue(
                    child,
                    "extension-point",
                    f"cannot determine whether {child.name} extends {base.name}",
                    status="unverified",
                )
            elif inherited:
                for name in sorted(candidates):
                    yield issue(
                        child,
                        "extension-point",
                        f"{name} overrides {base.name} without a declared extension point",
                        methods[name],
                    )
