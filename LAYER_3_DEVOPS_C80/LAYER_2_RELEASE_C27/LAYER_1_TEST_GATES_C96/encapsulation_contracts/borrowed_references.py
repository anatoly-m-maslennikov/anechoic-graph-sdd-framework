"""Track direct references to declared read-only inputs."""

import ast

from .contract_symbols import python


def parameters(unit):
    return python.parameter_names(unit.node.args)


def _mentions(node, names):
    return any(
        isinstance(item, ast.Name) and item.id in names
        for item in ast.walk(node)
    )


class Borrowed:
    def __init__(self, body, roots):
        self.roots = roots
        self.aliases = python.bindings(body)
        self.rebound = any(
            roots.intersection(python.bound_names(node))
            for node in python.scope_nodes(body)
        )
        self.names = roots | {
            name for name, value in self.aliases.items() if self.direct(value)
        }

    def direct(self, node):
        if node is None:
            return False
        return any(
            item.id in self.roots
            for item in python.reference_chain(node, self.aliases)
            if isinstance(item, ast.Name)
        )

    def touches(self, node):
        return node is not None and _mentions(node, self.names)

    def unsupported(self, node):
        if isinstance(node, (*python.FUNCTIONS, ast.Lambda, ast.ClassDef)):
            return self.touches(node)
        if isinstance(node, ast.withitem):
            return self.touches(node.context_expr)
        if isinstance(node, ast.NamedExpr):
            return self.touches(node.value)
        if isinstance(node, ast.comprehension):
            return self.touches(node.iter)
        targets, value = python.assignment(node)
        if not targets:
            return isinstance(node, (ast.For, ast.AsyncFor)) and self.touches(
                node.iter
            )
        if any(
            isinstance(target, ast.Name) and target.id in self.roots
            for target in targets
        ):
            return True
        if isinstance(value, ast.Call):
            return False
        return self.touches(value) and not all(
            isinstance(target, ast.Name)
            and self.aliases.get(target.id) is value
            and self.direct(value)
            for target in targets
        )


def stores(node, borrowed):
    if isinstance(node, (ast.Attribute, ast.Subscript)):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            return borrowed.direct(node.value)
    return False


def selected_arguments(call, unit):
    arguments = list(call.args)
    if any(isinstance(node, ast.Starred) for node in arguments):
        return None
    node = unit.node
    if not isinstance(node, python.FUNCTIONS):
        return None
    method = unit.kind == "method" or "." in unit.name
    static = any(
        isinstance(item, ast.Name) and item.id == "staticmethod"
        for item in node.decorator_list
    )
    if method and not static and isinstance(call.func, ast.Attribute):
        arguments.insert(0, call.func.value)
    positional = python.positional_arguments(node)
    if len(arguments) > len(positional):
        return None
    selected = {
        param.arg: value
        for param, value in zip(positional, arguments, strict=False)
    }
    for keyword in call.keywords:
        if keyword.arg not in parameters(unit) or keyword.arg in selected:
            return None
        selected[keyword.arg] = keyword.value
    return selected
