"""Build Project Structure from resolved Identity declarations and a published Model."""

from collections import defaultdict

from local_duckdb import query_rows


ENDPOINT_FLOWS = ("runtime_start_stop", "background", "end_user_request", "service")
ENDPOINT_PACKAGE_TEMPLATES = ("declared_package", "import_declaration")
IDENTITY_FIELDS = {
    "project_declaration": {"id", "name", "parameters"},
    "component_declaration": {"id", "name", "parent", "parameters"},
    **{template: {"id", "name", "owner"} for template in ENDPOINT_PACKAGE_TEMPLATES},
}

LEGACY_STRUCTURE_TEMPLATES = {
    "project_manifest": "project_declaration",
    "component_manifest": "component_declaration",
    "declared_package_manifest": "declared_package",
}


def structure_template_id(token):
    return LEGACY_STRUCTURE_TEMPLATES.get(token, token) if isinstance(token, str) else None


def _stable_id(identifier, prefix):
    suffix = identifier.removeprefix(prefix)
    return suffix != identifier and suffix.isascii() and suffix.isdecimal()


def _parameter_issue(parameters, rules, profiles):
    if not rules or not profiles:
        return "Published Model has no Component Parameters rules"
    if not isinstance(parameters, dict):
        return "Expected a Component Parameters object"
    if unknown := parameters.keys() - rules.keys():
        return f"Unknown Component Parameters: {', '.join(sorted(unknown))}"
    order = parameters.get("order")
    if (
        not isinstance(order, dict)
        or type(order.get("ordered")) is not bool
        or order.keys() - {"ordered", "number"}
        or ("number" in order and type(order["number"]) is not int)
    ):
        return "Expected Order with a Boolean ordered flag and an integer number when present"
    for name, rule in rules.items():
        if name == "order":
            continue
        if name not in parameters:
            if rule["cardinality"]["minimum"]:
                return f"Missing Component Parameter: {name}"
            continue
        value = parameters[name]
        bounds = rule["value_cardinality"]
        maximum = bounds["maximum"]
        values = value if maximum != 1 and isinstance(value, list) else [value]
        value_type = {"String": str, "Int": int}.get(rule["value_format"])
        if (
            len(values) < bounds["minimum"]
            or (maximum is not None and len(values) > maximum)
            or any(type(item) is not value_type for item in values)
        ):
            return f"Invalid value for Component Parameter: {name}"
    profile = {
        "ordered": order["ordered"],
        "has_number": "number" in order,
        "execution": parameters.get("execution"),
        "runtime_role": parameters.get("runtime_role"),
    }
    if profile not in profiles:
        return "Parameters violate the Model's Order or Execution/Runtime Role rule"
    return None


def _identity_issue(identity, template, rules, profiles):
    fields = IDENTITY_FIELDS[template]
    if not isinstance(identity, dict) or not all(
        isinstance(identity.get(field), str) and identity[field].strip()
        for field in fields - {"parameters"}
    ):
        return "Incomplete Identity"
    if template in ENDPOINT_PACKAGE_TEMPLATES:
        fields = fields | {"flow"}
        if "flow" in identity and identity["flow"] not in ENDPOINT_FLOWS:
            return "Unknown Endpoint flow"
    if identity.keys() - fields:
        return "Unexpected Identity fields"
    if template == "project_declaration":
        parameters = identity.get("parameters", {})
        if not isinstance(parameters, dict) or type(parameters.get("require_endpoint_flow", False)) is not bool:
            return "Project require_endpoint_flow must be Boolean"
    prefix = "EP" if template in ENDPOINT_PACKAGE_TEMPLATES else "C"
    if not _stable_id(identity["id"], prefix):
        return f"Invalid Identity ID: {identity['id']}"
    if template == "component_declaration" or "parameters" in identity:
        parameters = identity.get("parameters")
        if template == "project_declaration" and "require_endpoint_flow" in parameters:
            parameters = {key: value for key, value in parameters.items() if key != "require_endpoint_flow"}
            if not parameters:
                return None
        return _parameter_issue(parameters, rules, profiles)
    return None


REACHABLE_COMPONENTS = """
WITH RECURSIVE parent_edges AS (
    SELECT unnest(?::VARCHAR[]) AS id, unnest(?::VARCHAR[]) AS parent
), reachable(id) AS (
    SELECT ?::VARCHAR WHERE ?::VARCHAR IS NOT NULL
    UNION
    SELECT edge.id FROM parent_edges AS edge
    JOIN reachable AS parent ON edge.parent = parent.id
)
SELECT id FROM reachable WHERE id <> ?
"""


def _reachable_components(root, components, query):
    identifiers = list(components)
    parents = [row["parent"] for row in components.values()]
    return {identifier for (identifier,) in query(
        REACHABLE_COMPONENTS, [identifiers, parents, root, root, root]
    )}


def direct_endpoint_identities(declaration):
    """Resolve a Component's normalized Endpoint identities with its owner attached."""
    owner = declaration["identity"]["id"]
    members = declaration.get("direct_endpoints", [])
    if not isinstance(members, list):
        yield None, "Expected a list of direct Endpoint identities"
        return
    for member in members:
        if not isinstance(member, dict) or member.keys() - {"id", "name", "flow"}:
            yield None, "Expected a direct Endpoint ID and name"
            continue
        identity = {**member, "owner": owner}
        yield identity, _identity_issue(identity, "declared_package", {}, [])


def compile_structure(model, declarations, *, query=query_rows):
    """Return the usable Project, Components, Endpoints, and source warnings."""
    templates = defaultdict(list)
    for template in model.get("templates", []):
        templates[structure_template_id(template["id"])].append(template)
    rules = {
        row["label"].lower().replace(" ", "_"): row["value_constraints"]
        for row in model.get("nodes", [])
        if row.get("parent") == "Component.Parameters" and "value_constraints" in row
    }
    profiles = model.get("component_parameter_profiles", [])
    groups = {template: [] for template in IDENTITY_FIELDS}
    component_declarations = {}
    warnings = []

    def warn(source, diagnostic):
        warnings.append({"source": source, "diagnostic": diagnostic})

    for declaration in declarations:
        if not isinstance(declaration, dict):
            warn("structure", "Expected an Identity declaration")
            continue
        if declaration.get("status") != "active":
            continue
        template = structure_template_id(declaration.get("template"))
        if template is None:
            warn("structure", "Expected a Template name")
            continue
        if template not in groups:
            continue
        source = declaration.get("source")
        if not isinstance(source, str) or not source.strip():
            warn("structure", f"Missing source for {template} Identity")
            continue
        matches = templates[template]
        if len(matches) != 1 or matches[0]["scope"] != "project" or "Formal Identity" not in matches[0]["sections"]:
            warn(source, f"Published Model does not admit {template} Identity")
            continue
        identity = declaration.get("identity")
        if issue := _identity_issue(identity, template, rules, profiles):
            warn(source, issue)
            continue
        carrier_parent = declaration.get("carrier_parent")
        identity_parent = identity.get("owner" if template in ENDPOINT_PACKAGE_TEMPLATES else "parent")
        if carrier_parent is not None and carrier_parent != identity_parent:
            warn(source, "Carrier and Formal Identity parents differ")
            continue
        row = {**identity, "source": source}
        groups[template].append(row)
        if template == "component_declaration":
            component_declarations.setdefault(identity["id"], declaration)

    projects = groups["project_declaration"]
    project = projects[0] if len(projects) == 1 else None
    if project is None:
        for candidate in projects:
            warn(candidate["source"], "More than one usable Active Project Declaration")
        if not projects:
            warn("project_declaration", "No usable Active Project Declaration")
    root = project["id"] if project is not None else None
    require_endpoint_flow = project is not None and project.get("parameters", {}).get("require_endpoint_flow", False)

    components = {}
    for component in groups["component_declaration"]:
        identifier = component["id"]
        if identifier == root or identifier in components:
            warn(component["source"], f"Repeated Component ID: {identifier}")
            continue
        components[identifier] = component
    reachable = _reachable_components(root, components, query)
    for identifier, component in list(components.items()):
        if identifier not in reachable:
            warn(component["source"], f"Parent {component['parent']} does not lead to the Project")
            del components[identifier]

    endpoints = {}
    endpoint_names = set()
    direct_endpoints = []
    for identifier, component in components.items():
        for endpoint, issue in direct_endpoint_identities(component_declarations[identifier]):
            if issue:
                warn(component["source"], issue)
            else:
                direct_endpoints.append({**endpoint, "source": component["source"]})
    packages = [row for template in ENDPOINT_PACKAGE_TEMPLATES for row in groups[template]]
    for endpoint in [*packages, *direct_endpoints]:
        identifier, owner, name = (endpoint[field] for field in ("id", "owner", "name"))
        if owner != root and owner not in components:
            warn(endpoint["source"], f"Unavailable Endpoint owner: {owner}")
        elif require_endpoint_flow and "flow" not in endpoint:
            warn(endpoint["source"], f"Endpoint flow required by Project settings: {identifier} ({owner}.{name})")
        elif identifier in endpoints or (owner, name) in endpoint_names:
            warn(endpoint["source"], f"Repeated Endpoint ID or name: {identifier} ({owner}.{name})")
        else:
            endpoints[identifier] = endpoint
            endpoint_names.add((owner, name))
    return project, components, endpoints, warnings
