"""Select the checked Formal Specs for the published Endpoint identities."""

from collections import defaultdict, deque

from PROJECT_STRUCTURE_C214.structure_engine import direct_endpoint_identities


class RejectedSpec(ValueError):
    """The compiler or checker rejected an authored declaration."""


def _admits_formal_spec(rules):
    if len(rules) != 1:
        return False
    rule, = rules
    section_sets = [rule["sections"], *rule.get("section_alternatives", [])]
    return any({"Formal Contract", "Formal Solution"} <= set(sections) for sections in section_sets)


def compile_formal_specs(model, project, components, endpoints, declarations, check_endpoint, check_call):
    """Build the valid Formal Spec set and report source warnings for excluded Specs."""
    templates = defaultdict(list)
    for rule in model["templates"]:
        if rule["scope"] == "project":
            templates[rule["id"]].append(rule)
    active = defaultdict(list)
    for row in declarations:
        if row["status"] == "active":
            active[row["source"]].append(row)
    identities = {(row["owner"], row["name"]): identifier for identifier, row in endpoints.items()}
    principals = {identifier: row["name"] for identifier, row in components.items()}
    if project is not None:
        principals[project["id"]] = project["name"]

    checked = {}
    warnings = []

    def warn(identifier, diagnostic):
        warnings.append({"source": endpoints[identifier]["source"], "endpoint_id": identifier,
                         "diagnostic": diagnostic})

    for identifier, endpoint in endpoints.items():
        matches = active.get(endpoint["source"], [])
        atom = matches[0] if len(matches) == 1 else None
        template = atom.get("template") if atom is not None else None
        rules = templates.get(template, []) if isinstance(template, str) else []
        endpoint_identity = {key: endpoint[key] for key in ("id", "owner", "name")}
        direct = None
        if template == "component_manifest":
            component = components.get(endpoint["owner"])
            identity = atom.get("identity")
            if isinstance(identity, dict) and component == {**identity, "source": atom["source"]}:
                direct = [row for row, issue in direct_endpoint_identities(atom) if issue is None]
        if template == "declared_package_manifest":
            matched_identity = atom.get("identity") == endpoint_identity
        else:
            matched_identity = direct is not None and direct.count(endpoint_identity) == 1
        if not _admits_formal_spec(rules) or endpoint["owner"] not in principals or not matched_identity:
            warn(identifier, "Formal Spec source does not match its published Endpoint and Model")
            continue
        contract, solution = atom.get("formal_contract"), atom.get("formal_solution")
        if not all(isinstance(section, str) and section.strip() for section in (contract, solution)):
            warn(identifier, "Expected a Formal Contract and Formal Solution")
            continue
        try:
            if direct is None:
                compiled = check_endpoint(endpoint, contract, solution)
            else:
                names = [row["name"] for row in direct]
                compiled = check_endpoint(endpoint, contract, solution, component_endpoints=names)
        except RejectedSpec as issue:
            warn(identifier, str(issue))
        else:
            checked[identifier] = {**compiled, "source": endpoint["source"],
                                   "formal_contract": contract, "formal_solution": solution}

    invalid = set()
    callers = {}
    for identifier, spec in checked.items():
        for owner, name in spec["calls"]:
            target = identities.get((owner, name))
            callers.setdefault(target, []).append(identifier)
            try:
                if target not in checked:
                    raise RejectedSpec(f"Unavailable Formal Spec for {owner}.{name}")
                check_call(identifier, target, principals[endpoints[identifier]["owner"]])
            except RejectedSpec as issue:
                invalid.add(identifier)
                warn(identifier, str(issue))
                break

    pending = deque(identifier for identifier in checked if identifier in invalid)
    while pending:
        dependency = pending.popleft()
        for caller in callers.get(dependency, []):
            if caller not in invalid:
                invalid.add(caller)
                pending.append(caller)
                warn(caller, f"Depends on skipped Formal Spec {dependency}")
    return {identifier: spec for identifier, spec in checked.items() if identifier not in invalid}, warnings
