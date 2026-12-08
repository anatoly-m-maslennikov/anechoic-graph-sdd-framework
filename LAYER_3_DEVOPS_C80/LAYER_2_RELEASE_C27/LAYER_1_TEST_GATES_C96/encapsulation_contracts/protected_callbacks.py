"""Check declared callbacks in protected Python regions."""

import ast

from .contract_symbols import call_arguments, python, reference_names
from .declared_interfaces import issue


def protected_callbacks(symbols, contract):
    for rule in contract.protected_callbacks:
        unit = symbols.get(rule.unit)
        aliases = python.bindings(unit.node.body)
        found = set()
        for node in python.scope_nodes(unit.node.body):
            if not isinstance(node, (ast.With, ast.AsyncWith)):
                continue
            matches = set().union(
                *(
                    reference_names(item.context_expr, aliases).intersection(
                        rule.contexts
                    )
                    for item in node.items
                )
            )
            if matches:
                found.update(matches)
                yield from _callback_issues(
                    unit, node.body, aliases, rule.callbacks
                )
        for name in set(rule.contexts) - found:
            yield issue(
                unit,
                "protected-callback",
                f"unresolved protected context {name}",
                status="unverified",
            )


def _callback_issues(unit, body, aliases, callbacks):
    for node in python.scope_nodes(body):
        if not isinstance(node, ast.Call):
            continue
        if reference_names(node.func, aliases).intersection(callbacks):
            yield issue(
                unit,
                "protected-callback",
                "external callback runs in a protected region",
                node,
            )
        elif any(
            reference_names(value, aliases).intersection(callbacks)
            for value in call_arguments(node)
        ):
            yield issue(
                unit,
                "protected-callback",
                "callback passed to another operation inside a protected region",
                node,
                "unverified",
            )
