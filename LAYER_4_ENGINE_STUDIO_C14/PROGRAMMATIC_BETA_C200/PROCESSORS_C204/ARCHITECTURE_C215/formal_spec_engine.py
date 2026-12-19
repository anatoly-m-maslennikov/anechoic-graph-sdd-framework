"""Select the checked Formal Specs for the published Endpoint identities."""

from collections import defaultdict, deque


class RejectedSpec(ValueError):
    """The compiler or checker rejected an authored declaration."""


def compile_formal_specs(model, project, components, endpoints, declarations, check_endpoint, check_call):
    """Build the valid Formal Spec set and report source warnings for excluded Specs."""
    templates = [
        rule for rule in model["templates"]
        if rule["id"] == "declared_package_manifest" and rule["scope"] == "project"
        and "Formal Contract" in rule["sections"]
    ]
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
        if (
            len(templates) != 1
            or atom is None
            or endpoint["owner"] not in principals
            or atom.get("template") != "declared_package_manifest"
            or atom.get("identity") != {key: endpoint[key] for key in ("id", "owner", "name")}
        ):
            warn(identifier, "Formal Spec source does not match its published Endpoint and Model")
            continue
        contract, solution = atom.get("formal_contract"), atom.get("formal_solution")
        if not isinstance(contract, str) or not contract.strip() or (
            solution is not None and (not isinstance(solution, str) or not solution.strip())
        ):
            warn(identifier, "Expected a Formal Contract and an optional nonempty Formal Solution")
            continue
        try:
            compiled = check_endpoint(endpoint, contract, solution)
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
