"""Admit explicitly declared Status edges against Continuant scopes."""


def compile_allowed_transitions(manifest, scopes):
    """Expand base edges for caller-supplied Model scopes and Status values.

    Each scope maps to (family, admissible Statuses, ancestor scopes). Edges retain
    their operation so a closure edge cannot admit a direct request.
    """
    if set(manifest) != {"statuses", "archive", "direct", "task_closure"}:
        raise ValueError("invalid Allowed Transitions sections")
    if manifest["statuses"] != {"final": ["archived"]}:
        raise ValueError("invalid final Status declaration")
    if manifest["archive"] != {"sources": "all_nonfinal", "target": "archived"}:
        raise ValueError("invalid Archive declaration")
    direct, closure = manifest["direct"], manifest["task_closure"]
    if not isinstance(direct, dict) or not isinstance(closure, dict):
        raise TypeError("invalid transition operations")
    supported = {"spec", "ticket", *scopes}
    if set(direct) - supported or set(closure) - {"task"}:
        raise ValueError("unknown transition scope")
    result = set()
    for scope, (family, values, ancestors) in scopes.items():
        values = set(values)
        if family not in {"spec", "ticket"} or "archived" not in values:
            raise ValueError(f"{scope}: invalid scope or Statuses")
        if any(parent not in scopes or parent == scope for parent in ancestors):
            raise ValueError(f"{scope}: unknown scope ancestor")
        for operation, groups in (("direct", direct), ("task_closure", closure)):
            applicable = (
                ([family] if operation == "direct" else []) + list(ancestors) + [scope]
            )
            for group in dict.fromkeys(applicable):
                transitions = groups.get(group, {})
                if not isinstance(transitions, dict):
                    raise TypeError(f"{group}: invalid transition declarations")
                for source, targets in transitions.items():
                    if (
                        not isinstance(targets, list)
                        or not targets
                        or len(targets) != len(set(targets))
                    ):
                        raise ValueError(f"{group}: invalid transition targets")
                    for target in targets:
                        if source not in values or target not in values:
                            raise ValueError(f"{scope}: unknown Status in transition")
                        if source == "archived":
                            raise ValueError(
                                f"{scope}: final Status has an outgoing edge"
                            )
                        if target == "draft" and (
                            operation != "direct"
                            or (family, source)
                            not in {("spec", "ready"), ("ticket", "in_queue")}
                        ):
                            raise ValueError(f"{scope}: unsupported return to Draft")
                        edge = (scope, operation, source, target)
                        if edge in result:
                            raise ValueError(f"{scope}: duplicate transition")
                        result.add(edge)
        for value in values - {"archived"}:
            edge = (scope, "direct", value, "archived")
            if edge in result:
                raise ValueError(f"{scope}: duplicate Archive transition")
            result.add(edge)
    return sorted(result)
