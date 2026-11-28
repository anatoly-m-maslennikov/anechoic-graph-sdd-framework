"""Normalize keyword Model declarations for the typed lowerers."""

import ast


def _declaration_call(tree):
    if not tree.body or not isinstance(tree.body[-1], ast.Expr):
        return None
    call = tree.body[-1].value
    if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name):
        return None
    return call


def _keywords(call):
    fields = {keyword.arg: keyword.value for keyword in call.keywords}
    if call.args or None in fields or len(fields) != len(call.keywords):
        raise ValueError(f"{call.func.id} requires distinct keyword arguments")
    return fields


def field_call_as_class(tree):
    """Use the existing bearer, scope and field checks for keyword forms."""
    call = _declaration_call(tree)
    if call is None or call.func.id not in {"property", "relation", "axis"}:
        return tree
    fields = _keywords(call)
    name = fields.get("name")
    base = "Relation" if call.func.id == "relation" else "Property"
    if isinstance(name, ast.Name):
        fields["name"] = ast.Constant(name.id)
    if call.func.id == "axis":
        if fields.keys() != {"name", "bearer", "allowed_values"}:
            raise ValueError("axis requires name, bearer and allowed_values")
        fields["axis"] = ast.Constant(True)
    elif "axis" in fields or "classification" in fields:
        raise ValueError("use axis() to declare an Axis")
    if "name" not in fields:
        raise ValueError(f"{call.func.id} requires a name")
    prefix = ast.unparse(ast.Module(body=tree.body[:-1], type_ignores=[]))
    declared_bases = {
        alias.name
        for statement in tree.body[:-1]
        if isinstance(statement, ast.ImportFrom)
        and statement.module == "anechoic.model"
        for alias in statement.names
    }
    if base not in declared_bases:
        prefix += f"\nfrom anechoic.model import {base}"
    assignments = "\n".join(
        f"    {key} = {ast.unparse(value)}" for key, value in fields.items()
    )
    return ast.parse(
        f"{prefix}\nclass ModelDeclaration({base}):\n{assignments}"
    )


def branch_axis_call(tree):
    """Read a separate inherited Node Axis assignment."""
    call = _declaration_call(tree)
    if call is None or call.func.id != "set_axis_branch":
        return None
    fields = _keywords(call)
    if len(tree.body) != 1 or fields.keys() != {
        "parent",
        "axis_name",
        "value",
    }:
        raise ValueError(
            "set_axis_branch requires parent, axis_name and value"
        )
    parent, axis, value = (fields[k] for k in ("parent", "axis_name", "value"))
    if (
        not isinstance(parent, ast.Name)
        or not isinstance(axis, ast.Name)
        or not isinstance(value, ast.Constant)
        or not isinstance(value.value, str)
    ):
        raise ValueError(
            "set_axis_branch requires Model names and a text value"
        )
    return parent.id, axis.id, value.value
