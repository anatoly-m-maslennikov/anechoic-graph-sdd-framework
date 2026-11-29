"""Apply declared branch axes before native Model inheritance."""

import ast

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.model.claims.claims__shared import (
    parse_native_model_claim,
)


def apply_axis_branches(records, assignments):
    if not assignments:
        return
    nodes, bases, allowed = _axis_targets(records)
    for source, scope, (parent, axis, value) in assignments:
        if parent not in nodes:
            raise ValueError(f"{source}: unknown branch root {parent}")
        if not _is_node_branch(parent, bases):
            raise ValueError(
                f"{source}: {parent} is outside the Node hierarchy"
            )
        if value not in allowed.get(axis, ()):
            raise ValueError(f"{source}: unadmitted Node axis {axis}={value}")
        index = nodes[parent]
        node_source, subject, claim = records[index]
        if scope != f"{subject}.{axis} Assignment":
            raise ValueError(
                f"{source}: branch Axis scope does not match parent"
            )
        records[index] = (
            node_source,
            subject,
            _assign_axis(claim, axis, value, source),
        )


def _axis_targets(records):
    nodes, bases, allowed = {}, {}, {}
    for index, (_, subject, claim) in enumerate(records):
        declaration = parse_native_model_claim(claim)
        args = declaration["arguments"]
        if args.get("entity_kind") == "Primary":
            name = args["entity_class"]
            nodes[name] = index
            bases[name] = next(
                cls["bases"]
                for cls in declaration["classes"]
                if cls["name"] == name
            )
        for axis, values in args.get("allowed_axis_values", {}).items():
            if subject == f"MODEL//ANECHOIC <+ Graph/Node >| {axis}":
                allowed[axis] = values
    return nodes, bases, allowed


def _is_node_branch(name, bases):
    seen, pending = set(), [name]
    while pending:
        node = pending.pop()
        if node == "Node":
            return True
        if node not in seen:
            pending.extend(bases.get(node, ()))
            seen.add(node)
    return False


def _assign_axis(claim, axis, value, source):
    tree = ast.parse(claim)
    declaration = next(
        item.value
        for item in tree.body
        if isinstance(item, ast.Expr)
        and isinstance(item.value, ast.Call)
        and isinstance(item.value.func, ast.Name)
        and item.value.func.id == "declare_entity"
    )
    axes = next(
        (
            item
            for item in declaration.keywords
            if item.arg in {"axes", "classifications"}
        ),
        None,
    )
    if axes is None:
        axes = ast.keyword(arg="axes", value=ast.Dict(keys=[], values=[]))
        declaration.keywords.append(axes)
    if any(key.value == axis for key in axes.value.keys):
        raise ValueError(f"{source}: duplicate branch assignment for {axis}")
    axes.value.keys.append(ast.Constant(axis))
    axes.value.values.append(ast.Constant(value))
    return ast.unparse(tree) + "\n"
