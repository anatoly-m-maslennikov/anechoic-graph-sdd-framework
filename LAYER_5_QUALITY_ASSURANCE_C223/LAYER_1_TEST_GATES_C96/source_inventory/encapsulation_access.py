"""Find Python private access and mutable reference transfers within a file."""

import ast

from . import encapsulation_bindings as python
from . import encapsulation_ownership as ownership


class _Scan(ast.NodeVisitor):
    def __init__(self):
        self.receivers = set()
        self.fields = set()
        self.parameters = set()
        self.aliases = {}
        self.modules = set()
        self.issues = set()

    def _scope(self, body, arguments=None, *, receivers=(), fields=()):
        previous = (
            self.receivers,
            self.fields,
            self.parameters,
            self.aliases,
            self.modules,
        )
        self.receivers, self.fields = receivers, fields
        self.parameters = (
            set(python.parameter_names(arguments)) if arguments else set()
        )
        self.aliases = python.bindings(body)
        self.modules = self.modules | python.module_imports(body)
        for statement in body:
            self.visit(statement)
        (
            self.receivers,
            self.fields,
            self.parameters,
            self.aliases,
            self.modules,
        ) = previous

    def _header(self, node):
        for field, value in ast.iter_fields(node):
            if field == "body":
                continue
            if isinstance(value, ast.AST):
                self.visit(value)
            elif isinstance(value, list):
                for child in value:
                    self.visit(child)

    def visit_Module(self, node):
        self._scope(node.body)

    def visit_ClassDef(self, node):
        self._header(node)
        fields = ownership.mutable_fields(node)
        for statement in node.body:
            if isinstance(statement, python.FUNCTIONS):
                self._method(statement, node.name, fields)
            else:
                self._scope([statement])

    def _method(self, node, owner, fields):
        self._header(node)
        self._scope(
            node.body,
            node.args,
            receivers=python.method_receivers(node, owner),
            fields=fields,
        )

    def visit_FunctionDef(self, node):
        self._header(node)
        self._scope(node.body, node.args)

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node):
        self.visit(node.args)
        self._scope([node.body], node.args)

    def _issue(self, node, kind, name):
        self.issues.add((node.lineno, node.col_offset + 1, kind, name))

    def _access(self, node, receiver, name, kind):
        receiver = python.origin(receiver, self.aliases)
        if isinstance(receiver, ast.Name) and receiver.id in self.receivers:
            return
        if (
            kind != "private-write"
            and python.dotted_name(receiver) in self.modules
        ):
            return
        self._issue(node, kind, name)

    def _write(self, node, target):
        field = python.field_on(target, self.aliases)
        if field is not None:
            self._access(node, field.value, field.attr, "private-write")

    def visit_Attribute(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self._write(node, node)
        elif isinstance(node.ctx, ast.Load) and python.private(node.attr):
            self._access(node, node.value, node.attr, "private-read")
        self.generic_visit(node)

    def visit_Subscript(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self._write(node, node)
        self.generic_visit(node)

    def visit_AugAssign(self, node):
        if isinstance(node.target, ast.Name):
            self._write(node.target, node.target)
        self.generic_visit(node)

    def visit_Assign(self, node):
        targets, value = python.assignment(node)
        value = python.origin(value, self.aliases)
        if isinstance(value, ast.Name) and value.id in self.parameters:
            for target in targets:
                field = ownership.owned_field(
                    target, self.aliases, self.receivers
                )
                if field in self.fields:
                    self._issue(target, "retained-mutable-input", field)
        self.generic_visit(node)

    visit_AnnAssign = visit_Assign

    def _escape(self, node, value):
        if not self.fields:
            return
        for name in ownership.escaping_fields(
            value, self.aliases, self.receivers, self.fields
        ):
            self._issue(node, "mutable-reference-escape", name)

    def visit_Return(self, node):
        self._escape(node, node.value)
        self.generic_visit(node)

    visit_Yield = visit_Return

    def _call_access(self, node):
        target = python.reflective_target(node)
        if target is not None:
            kind, receiver, name = target
            if isinstance(name, str) and python.private(name):
                self._access(node, receiver, name, kind)
            elif kind == "private-write":
                self._write(node, receiver)
        callee = python.origin(node.func, self.aliases)
        if isinstance(callee, ast.Attribute) and python.private(callee.attr):
            self._access(node, callee.value, callee.attr, "private-call")
        if (
            isinstance(node.func, ast.Attribute)
            and node.func.attr in python.MUTATORS
        ):
            self._write(node, node.func.value)

    def visit_Call(self, node):
        self._call_access(node)
        arguments = ownership.external_arguments(
            node, self.aliases, self.receivers
        )
        for argument in arguments:
            self._escape(argument, argument)
        self.generic_visit(node)


def diagnostics(tree):
    scan = _Scan()
    scan.visit(tree)
    accesses = {
        (line, column, name)
        for line, column, kind, name in scan.issues
        if kind in {"private-write", "private-call"}
    }
    return sorted(
        (line, column, kind, name)
        for line, column, kind, name in scan.issues
        if kind != "private-read" or (line, column, name) not in accesses
    )
