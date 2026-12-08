"""Resolve direct SystemExit handoffs for Python CLI functions."""

import ast
from collections import Counter

from ..source_inventory import source_inventory__shared as sources


python = sources.encapsulation_bindings


def failure_status(value):
    return type(value) is int and 1 <= value <= 255


def _main_guard(test):
    match test:
        case ast.Compare(
            left=ast.Name(id="__name__"),
            ops=[ast.Eq()],
            comparators=[ast.Constant(value="__main__")],
        ):
            return True
    return False


def _exit_target(statement):
    match statement:
        case ast.Raise(
            exc=ast.Call(
                func=ast.Name(id="SystemExit"),
                args=[ast.Call(func=ast.Name(id=name))],
                keywords=[],
            )
        ):
            return name
    return None


def entries(tree):
    nodes = tuple(python.scope_nodes(tree.body))
    bindings = Counter(
        name for node in nodes for name in python.bound_names(node)
    )
    if bindings["SystemExit"] or bindings["*"]:
        return {}
    functions = {
        node.name: node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and not node.decorator_list
        and bindings[node.name] == 1
    }
    direct = {
        name: statement.lineno
        for guard in tree.body
        if isinstance(guard, ast.If) and _main_guard(guard.test)
        for statement in guard.body
        if (name := _exit_target(statement)) in functions
    }
    forwarded = {}
    for name, line in direct.items():
        for site in python.scope_nodes(functions[name].body):
            match site:
                case ast.Return(value=ast.Call(func=ast.Name(id=target))) if (
                    target in functions
                ):
                    forwarded[functions[target].lineno] = line
    forwarded.update(
        (functions[name].lineno, line) for name, line in direct.items()
    )
    return forwarded


def evidence(tree, rows):
    destinations = entries(tree)
    if not destinations:
        return
    returns = {}
    for node in tree.body:
        if node.lineno not in destinations:
            continue
        for site in python.scope_nodes(node.body):
            if (
                isinstance(site, ast.Return)
                and isinstance(site.value, ast.Constant)
                and failure_status(site.value.value)
            ):
                returns[site.lineno, site.col_offset + 1] = (
                    destinations[node.lineno],
                    site.value.value,
                )
    for row in rows:
        if row["rule"] != "fallback_after_exception":
            continue
        if delivery := returns.get((row["line"], row["column"])):
            line, status = delivery
            row["priority"] = "review"
            row["delivery"] = (
                f"status {status} reaches SystemExit at line {line}"
            )
