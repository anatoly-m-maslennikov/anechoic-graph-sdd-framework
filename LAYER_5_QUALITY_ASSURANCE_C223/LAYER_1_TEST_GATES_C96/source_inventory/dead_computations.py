"""Prove bounded Python expressions inert without running project code."""

import ast
import operator


_BUILTINS = {
    "abs": abs,
    "bool": bool,
    "len": len,
    "max": max,
    "min": min,
    "round": round,
    "sum": sum,
}
BINDINGS = frozenset(_BUILTINS)
_BINARY = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}
_UNARY = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
    ast.Not: operator.not_,
}
_NUMBERS = {int, float, bool}
_SCALARS = _NUMBERS | {str, bytes, type(None)}


class Unverified(ValueError):
    """The expression lies outside the model."""


def _literal(value):
    if type(value) not in _SCALARS:
        raise Unverified
    if type(value) is int and value.bit_length() > 128:
        raise Unverified
    if isinstance(value, (bytes, str)) and len(value) > 1024:
        raise Unverified
    return value


def _helper(node):
    if not isinstance(node, ast.FunctionDef) or node.decorator_list:
        return False
    args = node.args
    return (
        not args.defaults
        and not args.kwonlyargs
        and args.vararg is None
        and args.kwarg is None
        and len(node.body) == 1
        and isinstance(node.body[0], ast.Return)
    )


class ExpressionProof:
    def __init__(self, body, local, counts, available):
        self.builtins = available
        self.helpers = {
            item.name: item
            for item in body
            if _helper(item) and item.name in local and counts[item.name] == 1
        }

    def inert(self, expression, line):
        try:
            self._value(expression, line, {}, 10)
        except ArithmeticError, TypeError, ValueError:
            return False
        return True

    def _value(self, node, line, bindings, depth):
        if not depth:
            raise Unverified
        match node:
            case ast.Constant(value=value):
                return _literal(value)
            case ast.Name(id=name) if name in bindings:
                return bindings[name]
            case ast.Tuple(elts=items) | ast.List(elts=items) if (
                len(items) <= 32
            ):
                values = [
                    self._value(item, line, bindings, depth - 1)
                    for item in items
                ]
                return tuple(values) if isinstance(node, ast.Tuple) else values
            case ast.UnaryOp(op=op, operand=operand) if type(op) in _UNARY:
                value = self._value(operand, line, bindings, depth - 1)
                if type(value) in _NUMBERS or isinstance(op, ast.Not):
                    return _literal(_UNARY[type(op)](value))
            case ast.BinOp(op=op, left=left, right=right) if (
                type(op) in _BINARY
            ):
                first = self._value(left, line, bindings, depth - 1)
                second = self._value(right, line, bindings, depth - 1)
                if type(first) in _NUMBERS and type(second) in _NUMBERS:
                    return _literal(_BINARY[type(op)](first, second))
            case ast.Call(func=ast.Name(id=name), args=args, keywords=[]) if (
                len(args) <= 8
            ):
                values = [
                    self._value(arg, line, bindings, depth - 1) for arg in args
                ]
                return self._call(name, values, line, bindings, depth)
        raise Unverified

    def _call(self, name, values, line, bindings, depth):
        if name in bindings:
            raise Unverified
        if name in self.builtins:
            return _literal(_BUILTINS[name](*values))
        helper = self.helpers.get(name)
        if helper is None or helper.lineno >= line:
            raise Unverified
        params = [*helper.args.posonlyargs, *helper.args.args]
        if len(params) != len(values):
            raise Unverified
        body = helper.body[0].value
        environment = dict(
            zip((arg.arg for arg in params), values, strict=True)
        )
        return (
            None
            if body is None
            else self._value(body, helper.lineno, environment, depth - 1)
        )
