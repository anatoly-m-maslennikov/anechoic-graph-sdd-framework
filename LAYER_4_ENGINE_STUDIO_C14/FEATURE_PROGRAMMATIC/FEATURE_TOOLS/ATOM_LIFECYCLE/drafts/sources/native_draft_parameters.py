"""Validate the selected Current revision and its proposed Draft changes."""

def _revision_parameters(selection, params):
    from .. import native_draft__shared as draft

    target = params["sourceCurrent"]
    if (
        not isinstance(target, dict)
        or set(target) != {"ref_id", "version"}
        or not isinstance(target["ref_id"], str)
        or not draft.re.fullmatch(
            draft.re.escape(selection.project_prefix)
            + r"-(?:S-[0-9]+(?:@[1-9][0-9]*)?|[TPC]-[0-9]+)",
            target["ref_id"],
        )
        or type(target["version"]) is not int
        or target["version"] < 1
    ):
        raise draft.common.InputError(
            "sourceCurrent",
            "Supply a Current carrier reference and positive Version.",
        )
    atom_id, _, exact_version = target["ref_id"].partition("@")
    if exact_version and exact_version != str(target["version"]):
        raise draft.common.InputError(
            "sourceCurrent", "The reference and Version disagree."
        )
    target = {**target, "ref_id": atom_id}
    changes = params.get("changes", {})
    if (
        not isinstance(changes, dict)
        or set(changes) - {"body"}
        or ("body" in changes and not isinstance(changes["body"], str))
    ):
        raise draft.common.InputError(
            "changes", "Supply only a Markdown body change."
        )
    return target, changes
