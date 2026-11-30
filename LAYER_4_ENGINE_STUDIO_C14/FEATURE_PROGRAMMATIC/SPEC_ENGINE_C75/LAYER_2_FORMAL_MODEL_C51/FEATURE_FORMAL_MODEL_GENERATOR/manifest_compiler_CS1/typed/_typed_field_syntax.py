"""Parse typed field declarations and their address references."""

import ast


def _parse_field_body(tree):
    imports = {}
    auxiliary_imports = []
    has_value_import = False
    cls = None
    for node in tree.body:
        if (
            isinstance(node, ast.ImportFrom)
            and node.level == 0
            and node.module == "anechoic.model"
        ):
            for alias in node.names:
                if alias.name == "*" or alias.asname or alias.name in imports:
                    raise ValueError(
                        "Model imports must be unique, unaliased names"
                    )
                imports[alias.name] = True
        elif (
            isinstance(node, ast.ImportFrom)
            and node.level == 0
            and node.module == "anechoic.formal_claims"
        ):
            has_value_import = _formal_imports(
                node, auxiliary_imports, has_value_import
            )
        elif (
            isinstance(node, ast.ImportFrom)
            and node.level == 0
            and node.module == "datetime"
            and all(a.name == "datetime" and not a.asname for a in node.names)
        ):
            auxiliary_imports.append(node)
        elif isinstance(node, ast.ClassDef) and cls is None:
            cls = node
        else:
            raise ValueError(
                "expected Model imports and one typed field class"
            )
    return imports, auxiliary_imports, has_value_import, cls


def _reference(node, imports, addresses):
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if (
        not isinstance(node, ast.Name)
        or node.id not in imports
        or node.id not in addresses
    ):
        raise ValueError(
            "address references must use an imported, unambiguous Model name"
        )
    alias = ".".join([node.id, *reversed(parts)])
    address = addresses.get(alias)
    if not isinstance(address, str) or not address:
        raise ValueError(f"unknown or ambiguous Model reference: {alias}")
    return ast.Constant(address)


def _references(node, imports, addresses):
    if not isinstance(node, (ast.Tuple, ast.List)):
        raise ValueError("address references must be a tuple or list")
    return type(node)(
        elts=[_reference(item, imports, addresses) for item in node.elts],
        ctx=ast.Load(),
    )


def _endpoints(node, imports, addresses):
    if isinstance(node, (ast.Tuple, ast.List)):
        return type(node)(
            elts=[_endpoints(item, imports, addresses) for item in node.elts],
            ctx=ast.Load(),
        )
    if not isinstance(node, ast.Dict):
        raise ValueError("endpoints must be literal dictionaries")
    values = []
    for key, value in zip(node.keys, node.values):
        if not isinstance(key, ast.Constant) or not isinstance(key.value, str):
            raise ValueError("endpoint keys must be strings")
        if key.value == "entity_paths":
            value = _references(value, imports, addresses)
        elif key.value in {"source_endpoint", "target_endpoint"}:
            value = _endpoints(value, imports, addresses)
        values.append(value)
    return ast.Dict(keys=node.keys, values=values)


def _formal_imports(node, auxiliary_imports, has_value_import):
    for alias in node.names:
        if alias.asname or alias.name not in {"Cardinality", "value"}:
            raise ValueError("unsupported formal_claims import")
        if alias.name == "value":
            if has_value_import:
                raise ValueError("duplicate value import")
            has_value_import = True
        else:
            auxiliary_imports.append(
                ast.ImportFrom(module=node.module, names=[alias], level=0)
            )
    return has_value_import
