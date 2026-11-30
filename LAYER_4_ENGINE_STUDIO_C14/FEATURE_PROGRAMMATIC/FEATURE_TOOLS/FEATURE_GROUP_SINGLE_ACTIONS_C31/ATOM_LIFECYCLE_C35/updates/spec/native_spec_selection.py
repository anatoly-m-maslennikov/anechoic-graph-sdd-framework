"""Validate selection for a SPEC status change."""


def select_spec_status(host, selection, params, current_rows):
    target, status = _request(host, selection, params)
    atom_id, _, exact_version = target["ref_id"].partition("@")
    draft = exact_version.endswith("-draft")
    if exact_version and exact_version.removesuffix("-draft") != str(
        target["version"]
    ):
        raise host.InputError(
            "target", "The SPEC reference and Version disagree."
        )
    matching = [
        row
        for row in current_rows
        if row.get("id") == atom_id and row.get("version") == target["version"]
    ]
    matches = [
        row
        for row in matching
        if row.get("status_group") == ("Draft" if draft else "Current")
    ]
    if (
        not draft
        and not matches
        and any(row.get("status_group") == "Archived" for row in matching)
    ):
        raise host.InputError(
            "target", "An Archived SPEC cannot change Status."
        )
    if len(matches) != 1:
        raise host.SourceChanged(
            "SPEC selection is missing, ambiguous, or stale."
        )
    selected = matches[0]
    if (selected.get("status"), status) not in {
        ("draft", "active"),
        ("ready", "active"),
        ("active", "archived"),
    }:
        raise host.InputError(
            "targetStatus",
            "Select a Draft or Ready to activate, or an Active SPEC to archive.",
        )
    return {**target, "ref_id": atom_id}, status, selected


def _request(host, selection, params):
    if not isinstance(params, dict) or set(params) != {
        "target",
        "targetStatus",
    }:
        raise host.InputError(
            "target", "Supply one Current SPEC target and Status."
        )
    target, status = params["target"], params["targetStatus"]
    if (
        not isinstance(target, dict)
        or set(target) != {"ref_id", "version"}
        or not isinstance(target["ref_id"], str)
        or not host.re.fullmatch(
            host.re.escape(selection.project_prefix)
            + r"-S-[0-9]+(?:@[1-9][0-9]*(?:-draft)?)?",
            target["ref_id"],
        )
        or type(target["version"]) is not int
        or target["version"] < 1
        or status not in {"active", "archived"}
    ):
        raise host.InputError(
            "target", "Supply a SPEC reference, Version and applicable Status."
        )
    return target, status
