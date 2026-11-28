"""Parse the keyword and legacy forms of a primary type declaration."""

import ast


_DECLARATION_BASES = {"Property", "Relation", "NodeConstraints"}


def _marker(call):
    if (
        isinstance(call, ast.Call)
        and isinstance(call.func, ast.Name)
        and call.func.id == "primary_entity"
    ):
        return _primary_entity(call)
    if (
        not isinstance(call, ast.Call)
        or not isinstance(call.func, ast.Name)
        or call.func.id != "node"
        or call.keywords
        or not call.args
        or any(not isinstance(arg, ast.Name) for arg in call.args)
    ):
        raise ValueError(
            "typed node marker requires a name and optional bases"
        )
    name, *bases = (arg.id for arg in call.args)
    if len(bases) != len(set(bases)) or set(bases) & _DECLARATION_BASES:
        raise ValueError("invalid typed node bases")
    return {
        "name": name,
        "bases": tuple(bases),
        "identity": None,
        "values": {},
        "axes": None,
    }


def _primary_entity(call):
    fields = {item.arg: item.value for item in call.keywords}
    parent = fields.get("parent")
    if (
        call.args
        or len(fields) != len(call.keywords)
        or fields.keys() - {"name", "parent", "identity"}
        or not isinstance(fields.get("name"), ast.Name)
        or (
            parent is not None
            and (
                not isinstance(parent, ast.Name)
                or parent.id in _DECLARATION_BASES
            )
        )
    ):
        raise ValueError(
            "primary_entity requires keyword-only name, optional parent "
            "and stable identity path"
        )
    return {
        "name": fields["name"].id,
        "bases": (parent.id,) if parent is not None else (),
        "identity": _identity_path(fields["identity"])
        if "identity" in fields
        else None,
        "values": {},
        "axes": None,
    }


def _identity_path(expression):
    segments = []
    while isinstance(expression, ast.Attribute):
        segments.append(expression.attr)
        expression = expression.value
    if not isinstance(expression, ast.Name):
        raise ValueError("identity requires a relative Property path")
    segments.append(expression.id)
    return ".".join(reversed(segments))
