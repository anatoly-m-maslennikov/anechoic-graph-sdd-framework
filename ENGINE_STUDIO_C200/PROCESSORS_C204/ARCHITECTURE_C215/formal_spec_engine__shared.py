"""Select the checked Formal Specs for the published Endpoint identities."""

import json
from collections import defaultdict, deque

from local_duckdb import query_rows
from PROJECT_STRUCTURE_C214.structure_engine__shared import (
    ENDPOINT_PACKAGE_TEMPLATES,
    canonical_facet_templates,
    direct_endpoint_identities,
    structure_template_id,
)


class RejectedSpec(ValueError):
    """The compiler or checker rejected an authored declaration."""


def _admits_formal_spec(rules, separate_access):
    if len(rules) != 1:
        return False
    (rule,) = rules
    section_sets = [rule["sections"], *rule.get("section_alternatives", [])]
    required = {"Formal Contract", "Formal Solution"}
    if separate_access:
        required.add("Formal Access")
    return any(required <= set(sections) for sections in section_sets)


MATCH_ACTIVE_SOURCES = """
WITH active AS (
    SELECT unnest(?::VARCHAR[]) AS source, unnest(?::VARCHAR[]) AS identity_payload,
           generate_subscripts(?::VARCHAR[], 1) AS position
), unique_source AS (
    SELECT source, min(position) AS position, min(identity_payload) AS identity_payload
    FROM active
    GROUP BY source
    HAVING count(*) = 1
), endpoints AS (
    SELECT unnest(?::VARCHAR[]) AS source, unnest(?::VARCHAR[]) AS identity_payload,
           generate_subscripts(?::VARCHAR[], 1) AS position
)
SELECT unique_source.position,
       coalesce(unique_source.identity_payload = endpoints.identity_payload, false)
FROM endpoints LEFT JOIN unique_source ON endpoints.source = unique_source.source
ORDER BY endpoints.position
"""


def _endpoint_identity(endpoint):
    return {
        key: endpoint[key]
        for key in ("id", "owner", "name", "flow")
        if key in endpoint
    }


def _match_active_sources(active, endpoints, query):
    active_sources = [row["source"] for row in active]
    endpoint_sources = [row["source"] for row in endpoints.values()]
    return query(
        MATCH_ACTIVE_SOURCES,
        [
            active_sources,
            [
                json.dumps(row.get("identity"), sort_keys=True)
                for row in active
            ],
            active_sources,
            endpoint_sources,
            [
                json.dumps(_endpoint_identity(row), sort_keys=True)
                for row in endpoints.values()
            ],
            endpoint_sources,
        ],
    )


def declaration_template_index(model, facet_name, sections):
    schema = model.get("canonical_model_schema")
    facet = schema.get(facet_name) if isinstance(schema, dict) else None
    field = "declaration_templates"
    if isinstance(facet, dict) and "manifest_templates" in facet:
        if field in facet:
            raise ValueError(
                "Published Model has ambiguous Formal Spec template indexes"
            )
        field = "manifest_templates"
    return canonical_facet_templates(model, facet_name, field, sections)


def _formal_spec_templates(model):
    sections = ("Formal Access", "Formal Contract", "Formal Solution")
    facet_name = "architecture_formal_spec_model"
    declaration_index = declaration_template_index(model, facet_name, sections)
    if declaration_index is not None:
        rules = canonical_facet_templates(
            model, facet_name, "rule_templates", ("Formal Claim",)
        )
        if rules is None or not {"policy", "behavior_trait"} <= rules.keys():
            raise ValueError(
                "Published Model lacks canonical Policy or Behavior Trait Templates"
            )
        if (
            model["canonical_model_schema"][facet_name].get("sections")
            != list(sections)
            or not {"component_declaration", *ENDPOINT_PACKAGE_TEMPLATES}
            <= declaration_index.keys()
        ):
            raise ValueError(
                "Published Model lacks canonical Formal Spec declarations or sections"
            )
    templates = defaultdict(list)
    for rule in model["templates"]:
        if rule["scope"] == "project":
            templates[structure_template_id(rule["id"])].append(rule)
    return declaration_index, templates


def _direct_endpoints(atom, component):
    identity = atom.get("identity")
    if isinstance(identity, dict) and component == {
        **identity,
        "source": atom["source"],
    }:
        return [
            row
            for row, issue in direct_endpoint_identities(atom)
            if issue is None
        ]
    return None


def _match_endpoint_declaration(
    endpoint, atom, matched_package, components, principals, template_indexes
):
    declaration_index, templates = template_indexes
    token = atom.get("template") if atom is not None else None
    template = structure_template_id(token)
    rules = templates.get(template, [])
    if declaration_index is not None and template not in declaration_index:
        rules = []
    separate_access = token == template
    direct = None
    if template == "component_declaration":
        direct = _direct_endpoints(atom, components.get(endpoint["owner"]))
    if template in ENDPOINT_PACKAGE_TEMPLATES:
        matched_identity = matched_package
    else:
        matched_identity = (
            direct is not None
            and direct.count(_endpoint_identity(endpoint)) == 1
        )
    if (
        not _admits_formal_spec(rules, separate_access)
        or endpoint["owner"] not in principals
        or not matched_identity
    ):
        return None
    return separate_access, direct


def _check_endpoint_spec(
    endpoint, atom, separate_access, direct, check_endpoint
):
    contract, solution = (
        atom.get("formal_contract"),
        atom.get("formal_solution"),
    )
    if not all(
        isinstance(section, str) and section.strip()
        for section in (contract, solution)
    ):
        return None, "Expected a Formal Contract and Formal Solution"
    access = atom.get("formal_access")
    if separate_access and (not isinstance(access, str) or not access.strip()):
        return None, "Expected a Formal Access definition"
    if not separate_access and access is not None:
        return (
            None,
            "Use the Declaration template for a separate Formal Access section",
        )
    scope: dict[str, object] = (
        {}
        if direct is None
        else {"component_endpoints": [row["name"] for row in direct]}
    )
    if separate_access:
        scope["access"] = access
    try:
        compiled = check_endpoint(endpoint, contract, solution, **scope)
    except RejectedSpec as issue:
        return None, str(issue)
    spec = {
        **compiled,
        "source": endpoint["source"],
        "formal_contract": contract,
        "formal_solution": solution,
    }
    if separate_access:
        spec["formal_access"] = access
    return spec, None


def _invalid_specs(
    checked, identities, endpoints, principals, check_call, warn
):
    invalid = set()
    callers = {}
    for identifier, spec in checked.items():
        for owner, name in spec["calls"]:
            target = identities.get((owner, name))
            callers.setdefault(target, []).append(identifier)
            try:
                if target not in checked:
                    raise RejectedSpec(
                        f"Unavailable Formal Spec for {owner}.{name}"
                    )
                check_call(
                    identifier,
                    target,
                    principals[endpoints[identifier]["owner"]],
                )
            except RejectedSpec as issue:
                invalid.add(identifier)
                warn(identifier, str(issue))
                break

    pending = deque(
        identifier for identifier in checked if identifier in invalid
    )
    while pending:
        dependency = pending.popleft()
        for caller in callers.get(dependency, []):
            if caller not in invalid:
                invalid.add(caller)
                pending.append(caller)
                warn(caller, f"Depends on skipped Formal Spec {dependency}")
    return invalid


def compile_formal_specs(
    model,
    project,
    components,
    endpoints,
    declarations,
    check_endpoint,
    check_call,
    *,
    query=query_rows,
):
    """Build the valid Formal Spec set and report source warnings for excluded Specs."""
    template_indexes = _formal_spec_templates(model)
    active = [row for row in declarations if row["status"] == "active"]
    source_matches = _match_active_sources(active, endpoints, query)
    identities = {
        (row["owner"], row["name"]): identifier
        for identifier, row in endpoints.items()
    }
    principals = {
        identifier: row["name"] for identifier, row in components.items()
    }
    if project is not None:
        principals[project["id"]] = project["name"]

    checked = {}
    warnings = []

    def warn(identifier, diagnostic):
        warnings.append(
            {
                "source": endpoints[identifier]["source"],
                "endpoint_id": identifier,
                "diagnostic": diagnostic,
            }
        )

    for (identifier, endpoint), (position, matched_package) in zip(
        endpoints.items(), source_matches, strict=True
    ):
        atom = active[position - 1] if position is not None else None
        match = _match_endpoint_declaration(
            endpoint,
            atom,
            matched_package,
            components,
            principals,
            template_indexes,
        )
        if match is None:
            warn(
                identifier,
                "Formal Spec source does not match its published Endpoint and Model",
            )
            continue
        separate_access, direct = match
        spec, diagnostic = _check_endpoint_spec(
            endpoint, atom, separate_access, direct, check_endpoint
        )
        if spec is None:
            warn(identifier, diagnostic)
        else:
            checked[identifier] = spec

    invalid = _invalid_specs(
        checked, identities, endpoints, principals, check_call, warn
    )
    return {
        identifier: spec
        for identifier, spec in checked.items()
        if identifier not in invalid
    }, warnings
