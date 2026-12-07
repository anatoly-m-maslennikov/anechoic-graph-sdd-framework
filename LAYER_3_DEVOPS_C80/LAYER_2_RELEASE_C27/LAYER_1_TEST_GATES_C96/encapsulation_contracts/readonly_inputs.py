"""Verify that modeled code does not write through borrowed inputs."""

import ast

from .borrowed_references import (
    Borrowed,
    parameters,
    selected_arguments,
    stores,
)
from .contract_symbols import call_arguments, python


_RULE = "read-only-input"


def _issue(unit, node, status, reason):
    return unit.path, node.lineno, _RULE, status, f"{unit.name}: {reason}"


def _call_site(unit, node):
    return unit.identity, ast.unparse(node.func)


def _call_rules(symbols, rules):
    return {(symbols.get(item.unit).identity, item.call) for item in rules}


class Check:
    def __init__(self, symbols, contract):
        self.symbols = symbols
        self.readers = _call_rules(symbols, contract.input_readers)
        self.mutators = _call_rules(symbols, contract.input_mutators)
        self.dispatch = {
            (symbols.get(item.unit).identity, item.call): symbols.get(
                item.target
            )
            for item in contract.input_dispatch
        }
        if (
            self.readers & self.mutators
            or (self.readers | self.mutators) & self.dispatch.keys()
        ):
            raise ValueError(
                "read-only input call has conflicting declarations"
            )

    def call(self, unit, node, borrowed, stack):
        receiver = (
            node.func.value
            if isinstance(node.func, ast.Attribute)
            else node.func
        )
        inputs = (receiver, *call_arguments(node))
        if not any(borrowed.touches(value) for value in inputs):
            return
        site = _call_site(unit, node)
        if site in self.mutators:
            status = (
                "violation"
                if not borrowed.rebound
                and any(borrowed.direct(value) for value in inputs)
                else "unverified"
            )
            yield _issue(
                unit,
                node,
                status,
                f"mutating call {site[1]} receives a read-only reference",
            )
            return
        if site in self.readers:
            return
        target = self.dispatch.get(site) or self.symbols.callee(unit, node)
        if target is not None:
            selected = selected_arguments(node, target)
            if selected is not None:
                names = frozenset(
                    name
                    for name, value in selected.items()
                    if borrowed.direct(value)
                )
                nested = any(
                    borrowed.touches(value) and name not in names
                    for name, value in selected.items()
                )
                if names and not nested and not borrowed.rebound:
                    yield from self.visit(target, names, stack, called=True)
                    return
        yield _issue(
            unit,
            node,
            "unverified",
            f"cannot resolve effects of {site[1]} on a read-only input",
        )

    def visit(self, unit, names, stack, *, called=False):
        frame = unit.identity, names
        if frame in stack:
            yield _issue(
                unit, unit.node, "unverified", "recursive read-only input flow"
            )
            return
        if unit.node.decorator_list and any(
            not isinstance(item, ast.Name)
            or item.id not in {"staticmethod", "classmethod"}
            for item in unit.node.decorator_list
        ):
            yield _issue(
                unit,
                unit.node,
                "unverified",
                "decorator may affect a read-only input",
            )
        borrowed = Borrowed(unit.node.body, names)
        if borrowed.rebound:
            yield _issue(
                unit, unit.node, "unverified", "read-only parameter is rebound"
            )
        for node in python.scope_nodes(unit.node.body):
            if stores(node, borrowed):
                yield _issue(
                    unit,
                    node,
                    "violation",
                    f"write through {ast.unparse(node)}",
                )
            if isinstance(node, ast.Call):
                yield from self.call(unit, node, borrowed, stack | {frame})
            if (
                isinstance(node, ast.AugAssign)
                and isinstance(node.target, ast.Name)
                and borrowed.direct(node.target)
            ):
                yield _issue(
                    unit,
                    node,
                    "unverified",
                    "in-place operation on a read-only reference",
                )
            if borrowed.unsupported(node):
                yield _issue(
                    unit,
                    node,
                    "unverified",
                    "read-only alias or binding is outside the modeled flow",
                )
            if (
                called
                and isinstance(node, (ast.Return, ast.Yield, ast.YieldFrom))
                and borrowed.touches(node.value)
            ):
                yield _issue(
                    unit,
                    node,
                    "unverified",
                    "caller can receive a read-only alias",
                )


def read_only_inputs(symbols, contract):
    check = Check(symbols, contract)
    for item in contract.read_only_inputs:
        unit = symbols.get(item.unit)
        if not isinstance(
            unit.node, python.FUNCTIONS
        ) or item.parameter not in parameters(unit):
            raise ValueError(
                f"{item.unit} has no parameter {item.parameter!r}"
            )
        yield from check.visit(unit, frozenset({item.parameter}), set())
