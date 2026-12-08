"""Check types exposed by interfaces and declared extension points."""

import ast

from .contract_symbols import python


_BUILTIN_TYPES = {
    "bool",
    "bytes",
    "bytearray",
    "complex",
    "dict",
    "float",
    "frozenset",
    "int",
    "list",
    "memoryview",
    "object",
    "range",
    "set",
    "str",
    "tuple",
    "type",
}
_STANDARD_TYPES = {
    "AsyncIterable",
    "AsyncIterator",
    "Awaitable",
    "Callable",
    "Collection",
    "Coroutine",
    "Dict",
    "Final",
    "FrozenSet",
    "Generator",
    "Iterable",
    "Iterator",
    "List",
    "Mapping",
    "MutableMapping",
    "MutableSequence",
    "Optional",
    "Sequence",
    "Set",
    "Tuple",
    "Type",
    "Union",
}


def issue(unit, rule, detail, node=None, status="violation"):
    return unit.path, (node or unit.node).lineno, rule, status, detail


def _references(annotation, symbols, path):
    if isinstance(annotation, (ast.Name, ast.Attribute)):
        yield annotation
    elif isinstance(annotation, ast.Constant) and isinstance(
        annotation.value, str
    ):
        try:
            body = ast.parse(annotation.value, mode="eval").body
        except SyntaxError:
            yield annotation
        else:
            yield from _references(body, symbols, path)
    elif isinstance(annotation, ast.Subscript):
        outer = symbols.standard_name(path, annotation.value)
        if outer == "typing.Literal":
            return
        if outer == "typing.Annotated" and isinstance(
            annotation.slice, ast.Tuple
        ):
            yield from _references(annotation.slice.elts[0], symbols, path)
            return
        yield from _references(annotation.value, symbols, path)
        yield from _references(annotation.slice, symbols, path)
    elif annotation is not None:
        for child in ast.iter_child_nodes(annotation):
            yield from _references(child, symbols, path)


def _annotations(unit):
    node = unit.node
    if isinstance(node, ast.ClassDef):
        for base in node.bases:
            yield base, base
        for field in node.body:
            if isinstance(field, ast.AnnAssign):
                yield field, field.annotation
        return
    arguments = [
        child
        for child in ast.iter_child_nodes(node.args)
        if isinstance(child, ast.arg)
    ]
    if unit.kind == "method" and python.method_receivers(
        node, unit.name.partition(".")[0]
    ) - {unit.name.partition(".")[0]}:
        arguments = arguments[1:]
    for argument in arguments:
        yield argument, argument.annotation
    yield node, node.returns


def _is_standard(name):
    if name.removeprefix("builtins.") in _BUILTIN_TYPES:
        return True
    module, _, item = name.rpartition(".")
    return module in {"typing", "collections.abc"} and item in _STANDARD_TYPES


def _type_issues(symbols, unit, visible):
    for node, annotation in _annotations(unit):
        if annotation is None:
            yield issue(
                unit,
                "interface-type",
                "missing interface annotation",
                node,
                "unverified",
            )
            continue
        for reference in _references(annotation, symbols, unit.path):
            binding = symbols.type(unit.path, reference)
            name = ast.unparse(reference)
            if binding is not None and binding not in visible:
                yield issue(
                    unit,
                    "interface-type",
                    f"{unit.name} exposes {name} from {binding[0]} outside the declared types",
                    node,
                )
            elif binding is None and not _is_standard(
                symbols.standard_name(unit.path, reference)
            ):
                yield issue(
                    unit,
                    "interface-type",
                    f"{unit.name}: unresolved interface type {name}",
                    node,
                    "unverified",
                )


def interface_types(symbols, contract):
    types = [symbols.get(name) for name in contract.exposed_types]
    exports = [symbols.get(name) for name in contract.exports]
    visible = {
        unit.identity for unit in (*types, *exports) if unit.kind == "class"
    }
    for unit in (*exports, *types):
        yield from _type_issues(symbols, unit, visible)
