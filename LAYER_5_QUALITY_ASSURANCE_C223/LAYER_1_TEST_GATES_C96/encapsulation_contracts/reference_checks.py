"""Check how declared values cross a boundary."""

import ast

from .contract_symbols import call_arguments, python, reference_names
from .declared_interfaces import issue


def _literal_values(node):
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        return node.elts
    return ()


class _References:
    def __init__(self, rule, aliases):
        self.rule = rule
        self.aliases = {
            name: value
            for name, value in aliases.items()
            if name != rule.expression
        }

    def exposure(self, node):
        value = python.origin(node, self.aliases)
        names = reference_names(node, self.aliases)
        if self.rule.expression in names:
            return {"direct"}
        if isinstance(value, ast.Call):
            return self._call(value)
        if isinstance(value, ast.Starred):
            return self._copied(value.value)
        if isinstance(value, ast.Dict):
            return self._mapping(value)
        if (
            isinstance(value, ast.Attribute)
            and value.attr in self.rule.capability_operations
        ):
            return self.exposure(value.value)
        if isinstance(value, ast.Subscript) and self.rule.mutable_children:
            found = self.exposure(value.value)
            return {"nested"} if found - {"unknown"} else found
        if isinstance(value, ast.Lambda):
            return self._closure(value)
        if isinstance(value, (ast.Name, ast.Attribute)) and any(
            self.rule.expression.startswith(name + ".") for name in names
        ):
            return {"unknown"}
        return set().union(
            *(self.exposure(item) for item in _literal_values(value))
        )

    def _mapping(self, node):
        exposure = set()
        for key, value in zip(node.keys, node.values):
            exposure.update(
                self._copied(value)
                if key is None
                else self.exposure(value) | self.exposure(key)
            )
        return exposure

    def _closure(self, node):
        references = [
            item
            for item in ast.walk(node.body)
            if isinstance(item, (ast.Name, ast.Attribute))
        ]
        for item in references:
            value = python.origin(item, self.aliases)
            if (
                isinstance(value, ast.Attribute)
                and value.attr in self.rule.capability_operations
                and self.exposure(value.value)
            ):
                return {"direct"}
        if any(
            self.rule.expression in reference_names(item, self.aliases)
            for item in references
        ):
            return {"unknown"}
        return set()

    def _shallow(self, found):
        if not found or found == {"unknown"}:
            return found
        if self.rule.kind == "capability":
            return {"unknown"}
        if self.rule.mutable_children or "nested" in found:
            return {"nested"}
        return found & {"unknown"}

    def _call(self, node):
        call = reference_names(node.func, self.aliases)
        if call.intersection(self.rule.independent_copies):
            return set()
        operands = call_arguments(node)
        if isinstance(node.func, ast.Attribute):
            operands = (node.func.value, *operands)
        if call.intersection(self.rule.shallow_copies):
            return set().union(*(self._copied(value) for value in operands))
        return (
            {"unknown"}
            if any(self.exposure(value) for value in operands)
            else set()
        )

    def _copied(self, node):
        found = self.exposure(node)
        if self.rule.expression in reference_names(node, self.aliases):
            return self._shallow(found)
        return found


def _exposures(node, model):
    if isinstance(node, (ast.Return, ast.Yield)):
        yield model.exposure(node.value)
    elif isinstance(node, ast.YieldFrom):
        yield model._copied(node.value)
    elif isinstance(node, ast.Call) and reference_names(
        node.func, model.aliases
    ).intersection(model.rule.external_calls):
        yield from map(model.exposure, call_arguments(node))


def owned_values(symbols, contract):
    for rule in contract.owned_values:
        unit = symbols.get(rule.unit)
        model = _References(rule, python.bindings(unit.node.body))
        yield from _owned_value_issues(unit, model)


def _owned_value_issues(unit, model):
    rule = model.rule
    category = (
        "capability-escape"
        if rule.kind == "capability"
        else "mutable-reference-escape"
    )
    nodes = tuple(python.scope_nodes(unit.node.body))
    if not any(
        isinstance(node, (ast.Name, ast.Attribute, ast.Subscript))
        and rule.expression in reference_names(node, model.aliases)
        for node in nodes
    ):
        yield issue(
            unit,
            category,
            f"unresolved owned value {rule.expression}",
            status="unverified",
        )
    for node in nodes:
        for exposure in _exposures(node, model):
            if exposure & {"direct", "nested"}:
                detail = (
                    "mutable children remain shared"
                    if "nested" in exposure
                    else "the live value crosses the boundary"
                )
                yield issue(
                    unit,
                    "nested-mutable-alias"
                    if "nested" in exposure
                    else category,
                    f"{rule.expression}: {detail}",
                    node,
                )
            elif "unknown" in exposure:
                yield issue(
                    unit,
                    category,
                    f"cannot resolve whether {rule.expression} escapes",
                    node,
                    "unverified",
                )
