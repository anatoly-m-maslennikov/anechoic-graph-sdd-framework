"""Check references to state owned by the source file."""

import ast

from ..source_inventory import source_inventory__shared as sources
from .module_symbols import declared_globals


python = sources.encapsulation_bindings
ownership = sources.encapsulation_ownership
_INSERTS = {
    "add": 0,
    "append": 0,
    "appendleft": 0,
    "insert": 1,
    "setdefault": 1,
}


def _mutable_names(body, inputs=()):
    aliases = python.bindings(body)
    return {
        item.id
        for node in python.scope_nodes(body)
        if isinstance(node, (ast.Assign, ast.AnnAssign))
        for item in ownership.mutable_targets(node, aliases, inputs)
        if isinstance(item, ast.Name)
    }


def mutable_globals(tree):
    names = _mutable_names(tree.body)
    for node in ast.walk(tree):
        if isinstance(node, python.FUNCTIONS):
            globals_ = declared_globals(python.scope_nodes(node.body))
            if globals_:
                inputs = ownership.mutable_parameters(node.args)
                names.update(globals_ & _mutable_names(node.body, inputs))
    return names


class ModuleState:
    def __init__(self, scope, state, functions, arguments):
        self.names = state - scope.shadowed
        self.functions = functions - scope.shadowed
        self.globals = scope.globals
        self.parameters = scope.parameters
        self.mutable = (
            ownership.mutable_parameters(arguments) if arguments else set()
        )
        self.aliases = {
            key: value
            for key, value in scope.aliases.items()
            if key not in self.names and key not in self.globals
        }

    def _state_name(self, value):
        if isinstance(value, ast.Name) and value.id in self.names:
            return value.id
        return None

    def _escaped(self, node, value):
        for name in ownership.escaping_names(
            value, self.aliases, self._state_name
        ):
            yield node, "module-mutable-reference-escape", name

    def _retained(self, node, target, value):
        value = python.origin(value, self.aliases)
        if not isinstance(value, ast.Name) or value.id not in self.parameters:
            return
        if isinstance(node, ast.Name) and node.id in self.globals:
            if value.id in self.mutable or target.id in self.names:
                yield node, "module-retained-mutable-input", target.id
        elif value.id in self.mutable:
            for item in python.reference_chain(target, self.aliases):
                if name := self._state_name(item):
                    yield node, "module-retained-mutable-input", name
                    return

    def _call(self, node):
        callee = python.origin(node.func, self.aliases)
        if isinstance(callee, ast.Name) and callee.id in self.functions:
            return
        if isinstance(callee, ast.Attribute):
            receiver = python.origin(callee.value, self.aliases)
            if self._state_name(receiver):
                position = _INSERTS.get(callee.attr)
                if position is not None and len(node.args) > position:
                    yield from self._retained(
                        node, receiver, node.args[position]
                    )
                return
        for argument in ownership.external_arguments(node, self.aliases, ()):
            yield from self._escaped(argument, argument)

    def findings(self, node):
        if isinstance(node, (ast.Return, ast.Yield)):
            yield from self._escaped(node, node.value)
        elif isinstance(node, ast.Call):
            yield from self._call(node)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)) and self.parameters:
            targets, value = python.assignment(node)
            for target in targets:
                if isinstance(
                    target, (ast.Name, ast.Subscript, ast.Attribute)
                ):
                    yield from self._retained(target, target, value)
