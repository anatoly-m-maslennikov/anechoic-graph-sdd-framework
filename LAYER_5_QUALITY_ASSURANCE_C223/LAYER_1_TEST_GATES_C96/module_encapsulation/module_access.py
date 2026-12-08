"""Check private access and writes to module state across resolved imports."""

import ast

from ..source_inventory import source_inventory__shared as sources
from .module_state import ModuleState, mutable_globals
from .module_symbols import Scope, imported, visible_imports


python = sources.encapsulation_bindings


class _Access:
    def __init__(self, file, graph, aliases, imports):
        self.file = file
        self.graph = graph
        self.aliases = aliases
        self.imports = imports

    def binding(self, node):
        return imported(node, self.aliases, self.imports, self.graph)

    def report(self, node, kind, binding, *, slot=False):
        if binding is None or binding[1] is None:
            return None
        owner, symbol = binding if slot else self.graph.owner(binding)
        if owner != self.file and symbol is not None:
            return node, kind, f"{symbol} ({owner})"
        return None

    def private(self, node, kind, binding):
        if (
            binding is not None
            and binding[1] is not None
            and python.private(binding[1])
        ):
            return self.report(node, kind, binding)
        return None

    def write(self, node, target):
        for item in python.reference_chain(target, self.aliases):
            if issue := self.report(node, "module-write", self.binding(item)):
                return issue
        return None

    def _reflective(self, node):
        parts = python.reflective_target(node)
        if parts is None:
            return None
        kind, receiver, name = parts
        binding = self.binding(receiver)
        if binding is None or not isinstance(name, str):
            return None
        owner, symbol = self.graph.owner(binding)
        if symbol is not None:
            return None
        if kind == "private-write":
            return self.report(node, "module-write", (owner, name), slot=True)
        return self.private(node, "module-private-read", (owner, name))

    def _call(self, node):
        yield self._reflective(node)
        yield self.private(
            node, "module-private-call", self.binding(node.func)
        )
        if (
            isinstance(node.func, ast.Attribute)
            and node.func.attr in python.MUTATORS
        ):
            yield self.write(node, node.func.value)

    def findings(self, node):
        if isinstance(node, (ast.Attribute, ast.Subscript)) and isinstance(
            node.ctx, (ast.Store, ast.Del)
        ):
            direct = self.report(
                node, "module-write", self.binding(node), slot=True
            )
            yield direct or self.write(node, node)
        elif isinstance(node, ast.Attribute) and isinstance(
            node.ctx, ast.Load
        ):
            yield self.private(node, "module-private-read", self.binding(node))
        elif isinstance(node, ast.Call):
            yield from self._call(node)
        elif isinstance(node, ast.AugAssign) and isinstance(
            node.target, ast.Name
        ):
            yield self.write(node, node.target)


class _Scan:
    def __init__(self, file, graph, tree):
        self.file = file
        self.graph = graph
        self.names = mutable_globals(tree)
        self.functions = {
            node.name
            for node in tree.body
            if isinstance(node, python.FUNCTIONS)
        }
        self.issues = set()

    def _record(self, issue):
        if issue is not None:
            node, kind, detail = issue
            self.issues.add((node.lineno, node.col_offset + 1, kind, detail))

    def visit_scope(
        self, body, arguments=None, *, parent=None, in_class=False
    ):
        scope = Scope(body, arguments, module=parent is None)
        found = list(scope.imported_bindings(self.graph.sites[self.file]))
        inherited, names, functions = parent or (
            {},
            self.names,
            self.functions,
        )
        imports = visible_imports(scope, found, inherited)
        state = ModuleState(
            scope, names | (self.names & scope.globals), functions, arguments
        )
        access = _Access(self.file, self.graph, state.aliases, imports)
        for node, _, binding in found:
            self._record(
                access.private(node, "module-private-import", binding)
            )
        nested = imports, state.names, state.functions
        for node in scope.nodes:
            self._visit(node, access, state, parent if in_class else nested)

    def _visit(self, node, access, state, parent):
        if isinstance(node, python.FUNCTIONS):
            self.visit_scope(node.body, node.args, parent=parent)
        elif isinstance(node, ast.ClassDef):
            self.visit_scope(node.body, parent=parent, in_class=True)
        elif isinstance(node, ast.Lambda):
            self.visit_scope([node.body], node.args, parent=parent)
        else:
            for issue in access.findings(node):
                self._record(issue)
            for issue in state.findings(node):
                self._record(issue)


def diagnostics(file, tree, graph):
    scan = _Scan(file, graph, tree)
    scan.visit_scope(tree.body)
    accesses = {
        (line, column, detail)
        for line, column, kind, detail in scan.issues
        if kind in {"module-write", "module-private-call"}
    }
    return sorted(
        (line, column, kind, detail)
        for line, column, kind, detail in scan.issues
        if kind != "module-private-read"
        or (line, column, detail) not in accesses
    )
