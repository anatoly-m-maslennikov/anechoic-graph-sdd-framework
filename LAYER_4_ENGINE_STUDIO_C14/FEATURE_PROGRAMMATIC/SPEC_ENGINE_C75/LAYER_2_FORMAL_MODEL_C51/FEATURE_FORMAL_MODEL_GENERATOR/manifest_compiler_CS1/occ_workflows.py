"""Bind Occurrent Workflows to already admitted direct and closure edges."""


def bind_transition_workflows(manifest, scopes, edges):
    if set(manifest) != {"default", "workflows"}:
        raise ValueError("invalid Transition Workflows sections")
    default = manifest["default"]
    if default != {"effects": ["move_status"]}:
        raise ValueError("invalid default Workflow")
    workflows = manifest["workflows"]
    if not isinstance(workflows, dict):
        raise TypeError("invalid Workflow declarations")
    edges = set(map(tuple, edges))
    candidates = {}
    for owner, declarations in workflows.items():
        matching = [
            (scope, [family, *ancestors, scope])
            for scope, (family, _, ancestors) in scopes.items()
            if owner in (family, *ancestors, scope)
        ]
        if not matching or not isinstance(declarations, dict):
            raise ValueError(f"{owner}: unknown Workflow scope")
        for name, rule in declarations.items():
            if not isinstance(rule, dict) or set(rule) not in (
                {"sources", "target", "effects"},
                {"sources", "targets", "effects"},
            ):
                raise ValueError(f"{owner}.{name}: invalid Workflow")
            sources = rule["sources"]
            targets = rule.get("targets", [rule.get("target")])
            effects = rule["effects"]
            if any(
                not isinstance(items, list)
                or not items
                or any(not isinstance(item, str) or not item for item in items)
                or len(items) != len(set(items))
                for items in (sources, targets, effects)
            ):
                raise ValueError(f"{owner}.{name}: invalid Workflow values")
            for scope, hierarchy in matching:
                for source in sources:
                    for target in targets:
                        edge = (scope, "direct", source, target)
                        if edge not in edges:
                            raise ValueError(
                                f"{owner}.{name}: Workflow edge is not admitted"
                            )
                        priority = hierarchy.index(owner)
                        candidates.setdefault(edge, []).append(
                            (priority, name, effects)
                        )
    result = []
    for edge in sorted(edges):
        choices = sorted(
            candidates.get(edge, []), key=lambda item: item[0], reverse=True
        )
        if len(choices) > 1 and choices[0][0] == choices[1][0]:
            raise ValueError(f"{edge}: competing Workflows")
        result.append(
            (edge, choices[0][1], choices[0][2])
            if choices
            else (edge, "default", default["effects"])
        )
    return result
