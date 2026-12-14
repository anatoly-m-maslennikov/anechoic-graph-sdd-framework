"""Build Project Structure from resolved identity declarations and a published Model."""


def _index(rows, title):
    index = {}
    for row in rows:
        identifier = row["id"]
        if not isinstance(identifier, str) or not identifier.strip() or identifier in index:
            raise ValueError(f"Missing or repeated {title} ID: {identifier}")
        index[identifier] = row
    return index


def _stable_id(identifier, prefix):
    suffix = identifier.removeprefix(prefix)
    return suffix != identifier and suffix.isascii() and suffix.isdecimal()


def compile_structure(model, declarations):
    """Read only the Identity of each Active Manifest in the admitted roster."""
    templates = _index(model["templates"], "Model Template")
    grouped = {"project_manifest": [], "component_manifest": [], "endpoint_manifest": []}
    identity_fields = {
        "project_manifest": {"id", "name", "parameters"},
        "component_manifest": {"id", "name", "parent", "parameters"},
        "endpoint_manifest": {"id", "name", "owner"},
    }
    for declaration in declarations:
        if declaration["status"] != "active":
            continue
        template = declaration["template"]
        if template not in grouped:
            continue
        rule = templates.get(template)
        if rule is None or rule["scope"] != "project" or "Formal Identity" not in rule["sections"]:
            raise ValueError(f"Published Model does not admit {template} Identity")
        identity = declaration["identity"]
        required = identity_fields[template] - {"parameters"}
        if not isinstance(identity, dict) or not all(
            isinstance(identity.get(field), str) and identity[field].strip() for field in required
        ):
            raise ValueError(f"Incomplete Identity at {declaration['source']}")
        if identity.keys() - identity_fields[template]:
            raise ValueError(f"Unexpected Identity fields at {declaration['source']}")
        grouped[template].append({**identity, "source": declaration["source"]})

    projects = grouped["project_manifest"]
    if len(projects) != 1:
        raise ValueError("Structure requires one Active Project Manifest")
    project = projects[0]
    components = _index(grouped["component_manifest"], "Component")
    endpoints = _index(grouped["endpoint_manifest"], "Endpoint")
    root = project["id"]
    if not isinstance(root, str) or root in components or not _stable_id(root, "C"):
        raise ValueError(f"Invalid or repeated Project Component ID: {root}")
    for identifier, component in components.items():
        if not _stable_id(identifier, "C"):
            raise ValueError(f"Invalid Component ID: {identifier}")
        seen = {identifier}
        parent = component["parent"]
        while parent != root:
            if parent in seen:
                raise ValueError(f"Component parent cycle: {identifier}")
            seen.add(parent)
            if parent not in components:
                raise ValueError(f"Unknown Component parent: {parent}")
            parent = components[parent]["parent"]
    endpoint_keys = set()
    for identifier, endpoint in endpoints.items():
        if not _stable_id(identifier, "EP"):
            raise ValueError(f"Invalid Endpoint ID: {identifier}")
        if endpoint["owner"] != root and endpoint["owner"] not in components:
            raise ValueError(f"Unknown Endpoint owner: {endpoint['owner']}")
        key = (endpoint["owner"], endpoint["name"])
        if key in endpoint_keys:
            raise ValueError(f"Repeated Endpoint name for {endpoint['owner']}: {endpoint['name']}")
        endpoint_keys.add(key)
    return project, components, endpoints
