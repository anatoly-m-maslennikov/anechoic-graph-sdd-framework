"""Resolve declared Code Units and interface types by symbol identity."""

import ast
from collections import defaultdict
from dataclasses import dataclass

from ..module_encapsulation import module_encapsulation__shared as imports
from ..source_inventory import source_inventory__shared as sources


python = sources.encapsulation_bindings
_DEFINITIONS = (*python.FUNCTIONS, ast.ClassDef)
_TYPE_MODULES = {"typing", "collections.abc", "builtins", "types"}


@dataclass(frozen=True)
class Unit:
    path: str
    name: str
    kind: str
    node: ast.AST

    @property
    def identity(self):
        return self.path, self.name


class Symbols:
    def __init__(self, trees, units, graph, calls=()):
        self.graph = graph
        self.by_identity = {}
        self.by_name = defaultdict(list)
        self.imports = {}
        self.standard = {}
        positions = {}
        keys = {}
        for path, tree in trees.items():
            scope = imports.Scope(tree.body, module=True)
            found = scope.imported_bindings(graph.sites[path])
            self.imports[path] = imports.visible_imports(scope, found, {})
            self.standard[path] = _standard_imports(scope)
            positions[path] = {
                (node.lineno, node.col_offset): node
                for node in ast.walk(tree)
                if isinstance(node, _DEFINITIONS)
            }
        for key, module, kind, name, line, column in units:
            path = module.removeprefix("module:")
            if node := positions.get(path, {}).get((line, column)):
                unit = Unit(path, name, kind, node)
                keys[key] = unit
                self.by_name[name].append(unit)
                self.by_name[f"{path}:{name}"].append(unit)
        for units in self.by_name.values():
            if len(units) == 1:
                self.by_identity[units[0].identity] = units[0]

        self.calls = defaultdict(set)
        for caller, callee, line, column in calls:
            if caller in keys and callee in keys:
                self.calls[keys[caller].identity, line, column].add(
                    keys[callee]
                )

    def callee(self, unit, node):
        matches = self.calls.get(
            (unit.identity, node.lineno, node.col_offset), ()
        )
        return next(iter(matches)) if len(matches) == 1 else None

    def get(self, name):
        units = self.by_name[name]
        if len(units) != 1:
            raise ValueError(f"expected one declared Code Unit for {name!r}")
        return units[0]

    def type(self, path, expression):
        binding = imports.imported(
            expression, {}, self.imports[path], self.graph
        )
        if binding is not None:
            return self.graph.owner(binding)
        name = python.dotted_name(expression)
        return (path, name) if (path, name) in self.by_identity else None

    def standard_name(self, path, expression):
        name = python.dotted_name(expression)
        if name is None:
            return ""
        head, _, tail = name.partition(".")
        qualified = self.standard[path].get(head, head)
        return f"{qualified}.{tail}" if tail else qualified


def _standard_imports(scope):
    names = {}
    for node in scope.nodes:
        if (
            isinstance(node, ast.ImportFrom)
            and not node.level
            and node.module in _TYPE_MODULES
        ):
            names.update(
                (item.asname or item.name, f"{node.module}.{item.name}")
                for item in node.names
            )
        elif isinstance(node, ast.Import):
            names.update(
                (
                    item.asname or item.name.split(".")[0],
                    item.name if item.asname else item.name.split(".")[0],
                )
                for item in node.names
                if item.name in _TYPE_MODULES
            )
    return {
        name: value
        for name, value in names.items()
        if name not in scope.import_conflicts
    }


def reference_names(node, aliases):
    if node is None:
        return set()
    value = python.origin(node, aliases)
    names = {ast.unparse(node), ast.unparse(value)}
    if isinstance(value, ast.Attribute):
        names.update(
            f"{base}.{value.attr}"
            for base in reference_names(value.value, aliases)
        )
    return names


def call_arguments(call):
    return (*call.args, *(keyword.value for keyword in call.keywords))
