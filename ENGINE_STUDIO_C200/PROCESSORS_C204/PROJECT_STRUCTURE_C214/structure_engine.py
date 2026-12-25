"""Build Project Structure from resolved Identity declarations and a published Model."""

from collections import defaultdict

from local_duckdb import query_rows


ENDPOINT_FLOWS = (
    "runtime_start_stop",
    "background",
    "end_user_request",
    "service",
)
ENDPOINT_PACKAGE_TEMPLATES = ("declared_package", "import_declaration")
IDENTITY_FIELDS = {
    "project_declaration": {"id", "name", "parameters"},
    "component_declaration": {"id", "name", "parent", "parameters"},
    **{
        template: {"id", "name", "owner"}
        for template in ENDPOINT_PACKAGE_TEMPLATES
    },
}

LEGACY_STRUCTURE_TEMPLATES = {
    "project_manifest": "project_declaration",
    "component_manifest": "component_declaration",
    "declared_package_manifest": "declared_package",
}


def structure_template_id(token):
    return (
        LEGACY_STRUCTURE_TEMPLATES.get(token, token)
        if isinstance(token, str)
        else None
    )


def canonical_facet_templates(model, facet, field, required_sections):
    """Resolve a pinned C213 type index against its actual published Template catalog.

    Old exports without an index remain readable for compatibility; an index that is
    present but incomplete or inconsistent is never treated as a legacy export.
    """
    if "canonical_model_schema" not in model:
        return None
    schema = model["canonical_model_schema"]
    if not isinstance(schema, dict) or not isinstance(schema.get(facet), dict):
        raise ValueError(f"Published Model lacks canonical {facet} facet")
    entries = schema[facet].get(field)
    if not isinstance(entries, list) or not entries:
        raise ValueError(f"Published Model lacks canonical {facet}.{field}")
    catalog = model.get("templates", [])
    result = {}
    for entry in entries:
        if (
            not isinstance(entry, dict)
            or not isinstance(entry.get("id"), str)
            or not isinstance(entry.get("address"), str)
        ):
            raise ValueError(f"Invalid canonical {facet} Template reference")
        identifier, address = entry["id"], entry["address"]
        matches = [
            row
            for row in catalog
            if row.get("id") == identifier
            and row.get("address") == address
            and row.get("scope")
            == ("model" if facet == "model" else "project")
        ]
        if identifier in result or len(matches) != 1:
            raise ValueError(
                f"Canonical {facet} Template {identifier} differs from the published Model"
            )
        layouts = [
            matches[0]["sections"],
            *matches[0].get("section_alternatives", []),
        ]
        if not any(
            [section for section in layout if section in required_sections]
            == list(required_sections)
            for layout in layouts
        ):
            raise ValueError(
                f"Canonical {facet} Template {identifier} is missing or reorders a required section"
            )
        result[identifier] = matches[0]
    return result


def _stable_id(identifier, prefix):
    suffix = identifier.removeprefix(prefix)
    return suffix != identifier and suffix.isascii() and suffix.isdecimal()


def _valid_order(order):
    return (
        isinstance(order, dict)
        and type(order.get("ordered")) is bool
        and not (order.keys() - {"ordered", "number"})
        and ("number" not in order or type(order["number"]) is int)
    )


def _valid_parameter(value, rule):
    bounds = rule["value_cardinality"]
    maximum = bounds["maximum"]
    values = value if maximum != 1 and isinstance(value, list) else [value]
    value_type = {"String": str, "Int": int}.get(rule["value_format"])
    return (
        len(values) >= bounds["minimum"]
        and (maximum is None or len(values) <= maximum)
        and all(type(item) is value_type for item in values)
    )


def _non_order_parameter_issue(parameters, rules):
    for name, rule in rules.items():
        if name == "order":
            continue
        if name not in parameters:
            if rule["cardinality"]["minimum"]:
                return f"Missing Component Parameter: {name}"
            continue
        if not _valid_parameter(parameters[name], rule):
            return f"Invalid value for Component Parameter: {name}"
    return None


def _parameter_issue(parameters, rules, profiles):
    if not rules or not profiles:
        return "Published Model has no Component Parameters rules"
    if not isinstance(parameters, dict):
        return "Expected a Component Parameters object"
    if unknown := parameters.keys() - rules.keys():
        return f"Unknown Component Parameters: {', '.join(sorted(unknown))}"
    order = parameters.get("order")
    if not isinstance(order, dict) or not _valid_order(order):
        return "Expected Order with a Boolean ordered flag and an integer number when present"
    if issue := _non_order_parameter_issue(parameters, rules):
        return issue
    profile = {
        "ordered": order["ordered"],
        "has_number": "number" in order,
        "execution": parameters.get("execution"),
        "runtime_role": parameters.get("runtime_role"),
    }
    if profile not in profiles:
        return "Parameters violate the Model's Order or Execution/Runtime Role rule"
    return None


def _identity_parameter_issue(identity, template, rules, profiles):
    if template == "component_declaration" or "parameters" in identity:
        parameters = identity.get("parameters")
        if (
            template == "project_declaration"
            and isinstance(parameters, dict)
            and "require_endpoint_flow" in parameters
        ):
            parameters = {
                key: value
                for key, value in parameters.items()
                if key != "require_endpoint_flow"
            }
            if not parameters:
                return None
        return _parameter_issue(parameters, rules, profiles)
    return None


def _is_import_binding(identity, template):
    return (
        template == "import_declaration"
        and isinstance(identity, dict)
        and "registry" in identity
    )


def _identity_issue(identity, template, rules, profiles):
    if _is_import_binding(identity, template):
        fields = {"owner", "registry", "package", "module_name"}
        if identity.keys() != fields or not all(
            isinstance(identity[field], str) and identity[field].strip()
            for field in fields
        ):
            return "Incomplete Import Identity"
        if not _stable_id(identity["owner"], "C"):
            return "Invalid Import owner"
        return None
    return _declared_identity_issue(identity, template, rules, profiles)


def _declared_identity_issue(identity, template, rules, profiles):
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
        if (
            not isinstance(parameters, dict)
            or type(parameters.get("require_endpoint_flow", False)) is not bool
        ):
            return "Project require_endpoint_flow must be Boolean"
    prefix = "EP" if template in ENDPOINT_PACKAGE_TEMPLATES else "C"
    if not _stable_id(identity["id"], prefix):
        return f"Invalid Identity ID: {identity['id']}"
    return _identity_parameter_issue(identity, template, rules, profiles)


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
    return {
        identifier
        for (identifier,) in query(
            REACHABLE_COMPONENTS, [identifiers, parents, root, root, root]
        )
    }


def direct_endpoint_identities(declaration):
    """Resolve a Component's normalized Endpoint identities with its owner attached."""
    owner = declaration["identity"]["id"]
    members = declaration.get("direct_endpoints", [])
    if not isinstance(members, list):
        yield None, "Expected a list of direct Endpoint identities"
        return
    for member in members:
        if not isinstance(member, dict) or member.keys() - {
            "id",
            "name",
            "flow",
        }:
            yield None, "Expected a direct Endpoint ID and name"
            continue
        identity = {**member, "owner": owner}
        yield identity, _identity_issue(identity, "declared_package", {}, [])


def _identity_model(model):
    identities = canonical_facet_templates(
        model, "structure_model", "identity_templates", ("Formal Identity",)
    )
    if identities is not None and set(IDENTITY_FIELDS) - identities.keys():
        raise ValueError(
            "Published Model lacks a canonical Structure identity Template"
        )
    templates = defaultdict(list)
    for template in model.get("templates", []):
        templates[structure_template_id(template["id"])].append(template)
    rules = {
        row["label"].lower().replace(" ", "_"): row["value_constraints"]
        for row in model.get("nodes", [])
        if row.get("parent") == "Component.Parameters"
        and "value_constraints" in row
    }
    return (
        identities,
        templates,
        rules,
        model.get("component_parameter_profiles", []),
    )


def _active_sources(declarations, warn):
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
        if template not in IDENTITY_FIELDS:
            continue
        source = declaration.get("source")
        if not isinstance(source, str) or not source.strip():
            warn("structure", f"Missing source for {template} Identity")
            continue
        yield declaration, template, source


def _template_admits(matches, declared):
    return (
        len(matches) == 1
        and (declared is None or matches[0] == declared)
        and matches[0]["scope"] == "project"
        and "Formal Identity" in matches[0]["sections"]
    )


def _collect_identities(model, declarations, warn):
    identities, templates, rules, profiles = _identity_model(model)
    groups = {template: [] for template in IDENTITY_FIELDS}
    component_declarations = {}
    for declaration, template, source in _active_sources(declarations, warn):
        declared = identities[template] if identities is not None else None
        matches = templates[template]
        if not _template_admits(matches, declared):
            warn(source, f"Published Model does not admit {template} Identity")
            continue
        identity = declaration.get("identity")
        if issue := _identity_issue(identity, template, rules, profiles):
            warn(source, issue)
            continue
        assert isinstance(identity, dict)
        carrier_parent = declaration.get("carrier_parent")
        identity_parent = identity.get(
            "owner" if template in ENDPOINT_PACKAGE_TEMPLATES else "parent"
        )
        if carrier_parent is not None and carrier_parent != identity_parent:
            warn(source, "Carrier and Formal Identity parents differ")
            continue
        row = {**identity, "source": source}
        groups[template].append(row)
        if template == "component_declaration":
            component_declarations.setdefault(identity["id"], declaration)
    return groups, component_declarations


def _project_identity(projects, warn):
    project = projects[0] if len(projects) == 1 else None
    if project is None:
        for candidate in projects:
            warn(
                candidate["source"],
                "More than one usable Active Project Declaration",
            )
        if not projects:
            warn("project_declaration", "No usable Active Project Declaration")
    return project


def _components(root, declarations, query, warn):
    components = {}
    for component in declarations:
        identifier = component["id"]
        if identifier == root or identifier in components:
            warn(component["source"], f"Repeated Component ID: {identifier}")
            continue
        components[identifier] = component
    reachable = _reachable_components(root, components, query)
    for identifier, component in list(components.items()):
        if identifier not in reachable:
            warn(
                component["source"],
                f"Parent {component['parent']} does not lead to the Project",
            )
            del components[identifier]
    return components


def _direct_endpoints(components, component_declarations, warn):
    for identifier, component in components.items():
        for endpoint, issue in direct_endpoint_identities(
            component_declarations[identifier]
        ):
            if issue:
                warn(component["source"], issue)
            elif endpoint is not None:
                yield {**endpoint, "source": component["source"]}


def _endpoints(root, components, require_endpoint_flow, declarations, warn):
    endpoints = {}
    endpoint_names = set()
    for endpoint in declarations:
        identifier, owner, name = (
            endpoint[field] for field in ("id", "owner", "name")
        )
        if owner != root and owner not in components:
            warn(endpoint["source"], f"Unavailable Endpoint owner: {owner}")
        elif require_endpoint_flow and "flow" not in endpoint:
            warn(
                endpoint["source"],
                f"Endpoint flow required by Project settings: {identifier} ({owner}.{name})",
            )
        elif identifier in endpoints or (owner, name) in endpoint_names:
            warn(
                endpoint["source"],
                f"Repeated Endpoint ID or name: {identifier} ({owner}.{name})",
            )
        else:
            endpoints[identifier] = endpoint
            endpoint_names.add((owner, name))
    return endpoints


def _attach_imports(project, components, declarations, warn):
    packages = []
    for declaration in declarations:
        if not _is_import_binding(declaration, "import_declaration"):
            packages.append(declaration)
            continue
        owner = declaration["owner"]
        target = (
            project
            if project is not None and project["id"] == owner
            else components.get(owner)
        )
        if target is None:
            warn(declaration["source"], f"Unavailable Import owner: {owner}")
            continue
        imports = target.setdefault("imports", [])
        if any(
            binding["module_name"] == declaration["module_name"]
            for binding in imports
        ):
            warn(
                declaration["source"],
                f"Repeated Import module: {owner}.{declaration['module_name']}",
            )
            continue
        imports.append(declaration)
    return packages


def compile_structure(model, declarations, *, query=query_rows):
    """Return the usable Project, Components, Endpoints, and source warnings."""
    warnings = []

    def warn(source, diagnostic):
        warnings.append({"source": source, "diagnostic": diagnostic})

    groups, component_declarations = _collect_identities(
        model, declarations, warn
    )
    project = _project_identity(groups["project_declaration"], warn)
    root = project["id"] if project is not None else None
    requires_flow = project is not None and project.get("parameters", {}).get(
        "require_endpoint_flow", False
    )
    components = _components(
        root, groups["component_declaration"], query, warn
    )
    direct = list(_direct_endpoints(components, component_declarations, warn))
    packages = groups["declared_package"] + _attach_imports(
        project, components, groups["import_declaration"], warn
    )
    endpoints = _endpoints(
        root, components, requires_flow, [*packages, *direct], warn
    )
    return project, components, endpoints, warnings
