"""Compare a fix and a rewrite against the same reviewed obligations."""

from .evidence import scope_evidence

_CATEGORIES = frozenset({"code", "callers", "state", "tests", "verification"})


def obligation_delta(old, proposed):
    delta = {name: [] for name in ("keep", "change", "add", "remove")}
    for key in sorted(old.keys() | proposed.keys()):
        if key not in old:
            delta["add"].append(key)
        elif key not in proposed:
            delta["remove"].append(key)
        elif old[key] == proposed[key]:
            delta["keep"].append(key)
        else:
            delta["change"].append(key)
    return delta


def _estimate(plan):
    if plan is None:
        return None
    if plan.keys() != _CATEGORIES:
        raise ValueError("Estimates must include all five cost categories")
    low = high = 0
    for start, end in plan.values():
        if type(start) is not int or type(end) is not int or not 0 <= start <= end:
            raise ValueError("Expected a nonnegative ordered range in minutes")
        low += start
        high += end
    return low, high


def _recommend(fix, rewrite, feasible, unresolved):
    if set(feasible) != {"fix", "rewrite"} or any(
        value is not None and type(value) is not bool for value in feasible.values()
    ):
        raise ValueError("Declare feasibility for both plans")
    if unresolved or any(value is None for value in feasible.values()):
        return "unresolved"
    if feasible["fix"] and not feasible["rewrite"]:
        return "fix" if fix is not None else "unresolved"
    if feasible["rewrite"] and not feasible["fix"]:
        return "rewrite" if rewrite is not None else "unresolved"
    if not feasible["fix"] or fix is None or rewrite is None:
        return "unresolved"
    return "rewrite" if rewrite[1] < fix[0] else "fix"


def assess(graph, scope, *, old, proposed, fix, rewrite, feasible, unresolved=()):
    metrics, code_map = scope_evidence(graph, scope)
    fix_total, rewrite_total = _estimate(fix), _estimate(rewrite)
    gaps = [
        *unresolved,
        *(f"Read issue in {path}: {error}" for path, error in metrics["read_issues"]),
        *(f"Parse issue in {path}" for path in metrics["parse_issues"]),
    ]
    return {
        "scope": scope,
        "metrics": metrics,
        "code_map": code_map,
        "obligations": obligation_delta(old, proposed),
        "estimate_minutes": {"fix": fix_total, "rewrite": rewrite_total},
        "unresolved": gaps,
        "recommendation": _recommend(fix_total, rewrite_total, feasible, gaps),
    }
