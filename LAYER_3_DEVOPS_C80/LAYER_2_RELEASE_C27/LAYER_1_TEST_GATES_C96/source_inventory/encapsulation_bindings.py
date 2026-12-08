"""Resolve simple Python bindings within one lexical scope."""

import ast
from collections import Counter


FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
_SCOPES = (*FUNCTIONS, ast.ClassDef, ast.Lambda)
MUTATORS = {
    "add",
    "append",
    "appendleft",
    "clear",
    "discard",
    "extend",
    "extendleft",
    "insert",
    "pop",
    "popleft",
    "popitem",
    "remove",
    "reverse",
    "rotate",
    "setdefault",
    "sort",
    "update",
    "difference_update",
    "intersection_update",
    "symmetric_difference_update",
    "__delitem__",
    "__setitem__",
}


def private(name):
    return name.startswith("_") and not (
        name.startswith("__") and name.endswith("__")
    )


def scope_nodes(body):
    for node in body:
        yield node
        if isinstance(node, ast.AugAssign) and isinstance(
            node.target, ast.Name
        ):
            yield from scope_nodes([node.value])
        elif not isinstance(node, _SCOPES):
            yield from scope_nodes(ast.iter_child_nodes(node))


def assignment(node):
    if isinstance(node, ast.Assign):
        return node.targets, node.value
    if isinstance(node, ast.AnnAssign) and node.value is not None:
        return (node.target,), node.value
    return (), None


def bound_names(node):
    match node:
        case ast.Name(id=name, ctx=ast.Store() | ast.Del()):
            return (name,)
        case ast.Import(names=names) | ast.ImportFrom(names=names):
            return tuple(
                item.asname or item.name.split(".")[0] for item in names
            )
        case (
            ast.FunctionDef(name=name)
            | ast.AsyncFunctionDef(name=name)
            | ast.ClassDef(name=name)
        ):
            return (name,)
        case (
            ast.ExceptHandler(name=str() as name)
            | ast.MatchAs(name=str() as name)
            | ast.MatchStar(name=str() as name)
            | ast.MatchMapping(rest=str() as name)
        ):
            return (name,)
        case _:
            return ()


def bindings(body):
    counts = Counter()
    values = {}
    for node in scope_nodes(body):
        counts.update(bound_names(node))
        targets, value = assignment(node)
        values.update(
            (target.id, value)
            for target in targets
            if isinstance(target, ast.Name)
        )
    return {name: pair for name, pair in values.items() if counts[name] == 1}


def _position(node):
    return node.lineno, node.col_offset


def origin(node, aliases):
    while isinstance(node, ast.Name) and node.id in aliases:
        value = aliases[node.id]
        if _position(node) <= (value.end_lineno, value.end_col_offset):
            break
        node = value
    return node


def reference_chain(node, aliases):
    while True:
        node = origin(node, aliases)
        yield node
        if not isinstance(node, (ast.Attribute, ast.Subscript)):
            return
        node = node.value


def field_on(node, aliases):
    return next(
        (
            item
            for item in reference_chain(node, aliases)
            if isinstance(item, ast.Attribute) and private(item.attr)
        ),
        None,
    )


def positional_arguments(method):
    return method.args.posonlyargs + method.args.args


def parameter_names(arguments):
    return tuple(
        node.arg
        for node in ast.iter_child_nodes(arguments)
        if isinstance(node, ast.arg)
    )


def method_receivers(method, owner):
    positionals = positional_arguments(method)
    names = {owner}
    is_static = any(
        isinstance(item, ast.Name) and item.id == "staticmethod"
        for item in method.decorator_list
    )
    if positionals and not is_static:
        names.add(positionals[0].arg)
    return names


def module_imports(body):
    modules = set()
    for node in scope_nodes(body):
        if not isinstance(node, ast.Import):
            continue
        for item in node.names:
            modules.update(_module_names(item))
    return modules


def _module_names(item):
    if item.asname:
        return [item.asname]
    parts = item.name.split(".")
    return [".".join(parts[:index]) for index in range(1, len(parts) + 1)]


def dotted_name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = dotted_name(node.value)
        if parent is not None:
            return f"{parent}.{node.attr}"
    return None


def reflective_target(call):
    match call.func:
        case ast.Name(id="getattr" | "hasattr"):
            kind = "private-read"
        case (
            ast.Name(id="setattr" | "delattr")
            | ast.Attribute(
                value=ast.Name(id="object"), attr="__setattr__" | "__delattr__"
            )
        ):
            kind = "private-write"
        case _:
            return None
    if len(call.args) >= 2 and isinstance(call.args[1], ast.Constant):
        return kind, call.args[0], call.args[1].value
    return None
