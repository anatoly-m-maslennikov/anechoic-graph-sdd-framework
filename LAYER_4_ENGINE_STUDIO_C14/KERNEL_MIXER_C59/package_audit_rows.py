"""Build package audit rows from resolved pins."""

import json


def _audit_rows(
    packages,
    binding_states,
    pins,
    exact,
    selection,
    contracts,
    component_contracts,
    test_packages,
    test_sources,
    test_targets,
    markers,
):
    result = []
    for key, path in packages:
        state = binding_states.get(path, "missing")
        issues, resolved = _resolve_pins(pins[path], exact, selection)
        contract = contracts.get(path)
        test_issue = _test_issue(
            key, path, test_packages, test_sources, test_targets, markers
        )
        result.append(
            (
                key,
                path,
                "shared" in markers[path],
                "public" in markers[path],
                state != "missing",
                state,
                not issues if pins[path] else None,
                json.dumps(issues),
                contract,
                any(
                    kind == "implements" and ref == contract
                    for kind, ref in resolved
                )
                if contract
                else None,
                test_issue,
                _contract_coverage(
                    component_contracts.get(path, []), pins[path]
                ),
            )
        )
    return result


def _test_issue(key, path, test_packages, test_sources, test_targets, markers):
    if key in test_packages and key not in test_sources:
        return "missing_test_target"
    if key in test_targets and not markers[path]:
        return "missing_visibility_marker"
    return None


def _contract_coverage(refs, pins):
    return json.dumps(
        [{"ref": ref, "covered": ("implements", ref) in pins} for ref in refs]
    )


def _resolve_pins(pins, exact, selection):
    issues, resolved = [], []
    for kind, ref in pins:
        row, reason = exact.get(ref), None
        if row is not None:
            if not row["id"].startswith(selection.project_prefix + "-S-"):
                reason = "non_spec"
            elif row["status_group"] != "Current":
                reason = (
                    "archived"
                    if row["status_group"] == "Archived"
                    else "missing"
                )
            else:
                resolved.append((kind, row["_exact_ref"]))
        elif reason is None:
            reason = "missing"
        if reason:
            issues.append(
                {"entry_kind": kind, "reference": ref, "reason": reason}
            )
    return issues, resolved
