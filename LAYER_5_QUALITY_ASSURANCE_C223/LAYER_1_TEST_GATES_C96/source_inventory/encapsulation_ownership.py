"""Identify mutable private fields and direct transfers of their references."""

import ast

from . import encapsulation_bindings as python


_MUTABLE = frozenset(
    {
        "list",
        "dict",
        "set",
        "bytearray",
        "deque",
        "defaultdict",
        "Counter",
        "List",
        "Dict",
        "Set",
        "Deque",
        "MutableMapping",
        "MutableSequence",
        "MutableSet",
        "OrderedDict",
    }
)
_VALUE_READERS = frozenset(
    {
        "all",
        "any",
        "bool",
        "dict",
        "frozenset",
        "iter",
        "len",
        "list",
        "max",
        "min",
        "repr",
        "set",
        "sorted",
        "str",
        "sum",
        "tuple",
    }
)
_MUTABLE_LITERALS = (
    ast.List,
    ast.Dict,
    ast.Set,
    ast.ListComp,
    ast.DictComp,
    ast.SetComp,
)


def _name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _mutable_annotation(node):
    match node:
        case ast.BinOp(op=ast.BitOr(), left=left, right=right):
            return _mutable_annotation(left) or _mutable_annotation(right)
        case ast.Subscript(value=outer, slice=inner):
            if _name(outer) in {"Optional", "Union"}:
                return _mutable_annotation(inner)
            return _name(outer) in _MUTABLE
        case ast.Tuple(elts=items):
            return any(map(_mutable_annotation, items))
        case _:
            return _name(node) in _MUTABLE


def _mutable_value(node):
    return isinstance(node, _MUTABLE_LITERALS) or (
        isinstance(node, ast.Call) and _name(node.func) in _MUTABLE
    )


def mutable_parameters(arguments):
    positionals = arguments.posonlyargs + arguments.args
    defaults = zip(reversed(positionals), reversed(arguments.defaults))
    defaults = [*defaults, *zip(arguments.kwonlyargs, arguments.kw_defaults)]
    names = {
        parameter.arg for parameter, value in defaults if _mutable_value(value)
    }
    return names | {
        parameter.arg
        for parameter in ast.iter_child_nodes(arguments)
        if isinstance(parameter, ast.arg)
        and _mutable_annotation(parameter.annotation)
    }


def owned_field(node, aliases, receivers):
    field = python.origin(node, aliases)
    if isinstance(field, ast.Attribute) and python.private(field.attr):
        receiver = python.origin(field.value, aliases)
        if isinstance(receiver, ast.Name) and receiver.id in receivers:
            return field.attr
    return None


def mutable_targets(node, aliases, inputs=()):
    if isinstance(node, ast.AnnAssign) and _mutable_annotation(
        node.annotation
    ):
        return (node.target,)
    targets, value = python.assignment(node)
    value = python.origin(value, aliases)
    if _mutable_value(value) or (
        isinstance(value, ast.Name) and value.id in inputs
    ):
        return targets
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr in python.MUTATORS:
            return (node.func.value,)
    return ()


def mutable_fields(cls):
    names = {
        target.id
        for node in cls.body
        for target in mutable_targets(node, {})
        if isinstance(target, ast.Name) and python.private(target.id)
    }
    for method in cls.body:
        if not isinstance(method, python.FUNCTIONS):
            continue
        aliases = python.bindings(method.body)
        receivers = python.method_receivers(method, cls.name)
        inputs = mutable_parameters(method.args)
        for node in python.scope_nodes(method.body):
            for target in mutable_targets(node, aliases, inputs):
                names.add(owned_field(target, aliases, receivers))
    return names - {None}


def _literal_values(node):
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return tuple(
            item for item in node.elts if not isinstance(item, ast.Starred)
        )
    if isinstance(node, ast.Dict):
        return tuple(
            item
            for key, value in zip(node.keys, node.values)
            if key is not None
            for item in (key, value)
        )
    return ()


def escaping_fields(node, aliases, receivers, fields):
    def owned_name(value):
        name = owned_field(value, aliases, receivers)
        return name if name in fields else None

    yield from escaping_names(node, aliases, owned_name)


def escaping_names(node, aliases, name_for):
    pending = [node]
    seen = set()
    while pending:
        value = python.origin(pending.pop(), aliases)
        if value in seen:
            continue
        seen.add(value)
        name = name_for(value)
        if name is not None:
            yield name
        pending.extend(_literal_values(value))


def external_arguments(call, aliases, receivers):
    if isinstance(call.func, ast.Name) and call.func.id in _VALUE_READERS:
        return ()
    if isinstance(call.func, ast.Attribute):
        receiver = python.origin(call.func.value, aliases)
        if isinstance(receiver, ast.Name) and receiver.id in receivers:
            return ()
    return (
        *(
            argument
            for argument in call.args
            if not isinstance(argument, ast.Starred)
        ),
        *(
            keyword.value
            for keyword in call.keywords
            if keyword.arg is not None
        ),
    )
