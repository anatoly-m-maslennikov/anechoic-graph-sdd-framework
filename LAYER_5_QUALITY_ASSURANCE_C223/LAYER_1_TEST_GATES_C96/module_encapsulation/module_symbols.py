"""Bind Python lexical names to the resolved import graph."""

import ast
from collections import defaultdict

from ..source_inventory import source_inventory__shared as sources


python = sources.encapsulation_bindings


class ImportGraph:
    def __init__(self, result):
        self.sites = defaultdict(dict)
        for file, line, column, written, provider, symbol in result["imports"]:
            self.sites[file][line, column, written] = provider, symbol
        self.exports = {
            (file, name): (owner, symbol)
            for file, name, owner, symbol in result["exports"]
        }

    def owner(self, binding):
        return self.exports.get(binding, binding)


def declared_globals(nodes):
    return {
        name
        for node in nodes
        if isinstance(node, ast.Global)
        for name in node.names
    }


def _bindings(node):
    if isinstance(node, ast.Import):
        for item in node.names:
            yield item.asname or item.name, item.name
    elif isinstance(node, ast.ImportFrom):
        module = "." * node.level + (node.module or "")
        for item in node.names:
            yield item.asname or item.name, f"from {module} import {item.name}"


def _locally_bound(nodes):
    result = set()
    for node in nodes:
        result.update(python.bound_names(node))
        if isinstance(node, ast.AugAssign) and isinstance(
            node.target, ast.Name
        ):
            result.add(node.target.id)
    return result


class Scope:
    def __init__(self, body, arguments=None, *, module=False):
        self.nodes = tuple(python.scope_nodes(body))
        self.globals = declared_globals(self.nodes)
        parameters = python.parameter_names(arguments) if arguments else ()
        locals_ = (_locally_bound(self.nodes) | set(parameters)) - self.globals
        self.shadowed = set() if module else locals_
        self.import_conflicts = _locally_bound(
            node
            for node in self.nodes
            if not isinstance(node, (ast.Import, ast.ImportFrom))
        ) | set(parameters)
        self.aliases = python.bindings(body)
        self.parameters = set(parameters)

    def imported_bindings(self, sites):
        for node in self.nodes:
            for local, written in _bindings(node):
                binding = sites.get((node.lineno, node.col_offset, written))
                if binding is not None:
                    yield node, local, binding


def visible_imports(scope, found, inherited):
    imports = {
        key: value
        for key, value in inherited.items()
        if key.partition(".")[0] not in scope.shadowed
    }
    local_imports = defaultdict(set)
    for _, local, binding in found:
        local_imports[local].add(binding)
    imports.update(
        {
            name: next(iter(bindings))
            for name, bindings in local_imports.items()
            if len(bindings) == 1
            and name.partition(".")[0] not in scope.import_conflicts
        }
    )
    return imports


def imported(node, aliases, imports, graph):
    node = python.origin(node, aliases)
    key = python.dotted_name(node)
    if key in imports:
        return imports[key]
    if isinstance(node, ast.Attribute):
        target = imported(node.value, aliases, imports, graph)
        if target is not None:
            owner, name = graph.owner(target)
            if name is None:
                return owner, node.attr
    return None
