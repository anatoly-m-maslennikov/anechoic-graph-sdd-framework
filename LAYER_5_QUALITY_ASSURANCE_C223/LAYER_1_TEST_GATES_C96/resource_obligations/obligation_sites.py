"""Bind modeled effects and calls to Realization Graph Code Units."""

import ast
from collections import defaultdict
from dataclasses import dataclass

from ..source_inventory import source_inventory__shared as sources


python = sources.encapsulation_bindings


@dataclass(frozen=True)
class Unit:
    path: str
    name: str
    node: ast.FunctionDef | ast.AsyncFunctionDef


class Units:
    def __init__(self, trees, rows, calls):
        definitions = {
            path: {
                (node.lineno, node.col_offset): node
                for node in ast.walk(tree)
                if isinstance(node, python.FUNCTIONS)
            }
            for path, tree in trees.items()
        }
        self.by_key = {}
        self.names = defaultdict(list)
        for key, module, _, name, line, column in rows:
            path = module.removeprefix("module:")
            node = definitions.get(path, {}).get((line, column))
            if node is not None:
                self.by_key[key] = Unit(path, name, node)
                self.names[name].append(key)
                self.names[f"{path}:{name}"].append(key)
        self.calls = defaultdict(set)
        for source, target, line, column in calls:
            if source in self.by_key and target in self.by_key:
                self.calls[source, line, column].add(target)

    def key(self, name):
        matches = self.names.get(name, ())
        if len(matches) != 1:
            raise ValueError(f"expected one Code Unit for {name!r}")
        return matches[0]

    def location(self, key, node):
        unit = self.by_key[key]
        return f"{unit.path}:{node.lineno} {unit.name}"


def _first_argument_prefix(node):
    if not node.args:
        return ""
    value = node.args[0]
    if isinstance(value, ast.JoinedStr):
        value = value.values[0]
    if isinstance(value, ast.Constant) and isinstance(value.value, str):
        return value.value
    return ""


def _matches(node, declaration):
    return (
        isinstance(node, ast.Call)
        and ast.unparse(node.func) == declaration.call
        and (
            declaration.argument_prefix is None
            or _first_argument_prefix(node).startswith(
                declaration.argument_prefix
            )
        )
    )


class Model:
    def __init__(self, obligation, units):
        self.entry = units.key(obligation.entry)
        self.unmatched = []
        self.operations = self._bind(units, obligation.operations)
        self.dispatch = {
            site: units.key(declaration.target)
            for site, declaration in self._bind(
                units, obligation.dispatch
            ).items()
        }
        if self.operations.keys() & self.dispatch.keys():
            raise ValueError("a call site has both an effect and a dispatch")
        self.contexts = {
            (units.key(item.unit), item.expression): item
            for item in obligation.contexts
        }

    def _bind(self, units, declarations):
        found = {}
        for item in declarations:
            key = units.key(item.unit)
            matches = [
                node
                for node in python.scope_nodes(units.by_key[key].node.body)
                if _matches(node, item)
            ]
            if not matches:
                self.unmatched.append(f"{item.unit}: {item.call}")
            for node in matches:
                site = key, node.lineno, node.col_offset
                if site in found:
                    raise ValueError(
                        f"overlapping models at {units.location(key, node)}"
                    )
                found[site] = item
        return found
