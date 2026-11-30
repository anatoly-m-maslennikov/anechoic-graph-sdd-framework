"""Activate one SPEC and archive its Active predecessors."""

import yaml

from ...drafts.native_draft__shared import _summary, _validate_project_template
from ...drafts.native_draft_guards import _check_first_spec
from ..replacement.native_replacement_promotion import (
    _archive_replacements,
    _plan_replacement,
    _plan_replacements,
)
from . import native_update_spec__shared as host


def activate_spec(
    selection, selected, path, digest, root, capture, structure, validate
):
    predecessor = _active_predecessor(selected, capture.atoms)
    plans = _activation_plans(
        selection, selected, capture, structure, predecessor
    )
    try:
        destination, candidate, atom_id, version = _prepare_activation(
            selection,
            selected,
            path,
            digest,
            root,
            capture,
            predecessor,
            plans,
            validate,
        )
    except host.InputError, host.SourceChanged:
        raise
    except (OSError, RuntimeError, TypeError, ValueError) as error:
        raise host.SourceChanged(
            "Cannot confirm the SPEC activation candidate."
        ) from error
    return _write_activation(
        selection,
        selected,
        path,
        digest,
        plans,
        destination,
        candidate,
        atom_id,
        version,
    )


def _activation_plans(selection, selected, capture, structure, predecessor):
    plans = _plan_replacements(
        selection,
        selected,
        capture.atoms,
        structure,
        capture,
        previous=selected if selected["status"] == "ready" else predecessor,
    )
    if predecessor is not None:
        plans.insert(
            0,
            _plan_replacement(
                selection,
                selected,
                capture.atoms,
                structure,
                capture,
                (),
                predecessor["id"],
            ),
        )
    return plans


def _prepare_activation(
    selection,
    selected,
    path,
    digest,
    root,
    capture,
    predecessor,
    plans,
    validate,
):
    raw, bounds = host._selected_spec_bytes(selection, selected, path, digest)
    body = raw[bounds[2] :].decode("utf-8")
    source_header = selected["header_json"]
    if selected["status"] == "draft":
        _check_first_spec(selection, source_header, body, path, root)
    candidate = host._status_bytes(raw, bounds, path, "active")
    header = host.parse_carrier(candidate, path).metadata
    atom_id, version = selected["id"], selected["version"]
    if predecessor is not None and _summary(body) != _summary(
        predecessor["_content_bytes"].decode("utf-8")
    ):
        atom_id, version, header = _new_identity(
            selection, capture, atom_id, header
        )
        candidate = (
            "---\n" + yaml.safe_dump(header, sort_keys=False) + "---\n" + body
        ).encode()
    _validate_project_template(header, validate, body)
    host._check_replacement_activation(
        [{**selected, "id": atom_id, "header_json": header}],
        capture.atoms,
        {row["id"] for row, *_ in plans},
    )
    destination = host._spec_status_destination(
        selection,
        root,
        path,
        source_header,
        header,
        body,
        draft=selected["status"] == "draft",
    )
    _check_activation_destination(destination, plans)
    return destination, candidate, atom_id, version


def _active_predecessor(selected, rows):
    current = [
        row
        for row in rows
        if row.get("id") == selected["id"] and row.get("status") == "active"
    ]
    if (
        len(current) > 1
        or current
        and current[0]["version"] >= selected["version"]
    ):
        raise host.InputError(
            "target", "Select a revision newer than the Active SPEC."
        )
    return next(iter(current), None)


def _new_identity(selection, capture, old_id, header):
    number = host.common.next_native_number(selection, capture, "S")
    atom_id = f"{selection.project_prefix}-S-{number}"
    relations = dict(header.get("relations", {}))
    relations["IS_REPLACEMENT_FOR"] = [
        *relations.get("IS_REPLACEMENT_FOR", []),
        old_id,
    ]
    header = {
        **header,
        "state": {**header["state"], "version": 1},
        "relations": relations,
    }
    if "atom_id" in header:
        header["atom_id"] = atom_id
    else:
        header["identity"] = {**header["identity"], "atom_id": atom_id}
    return atom_id, 1, header


def _check_activation_destination(destination, plans):
    retiring = {path for _, path, _, _ in plans}
    if (
        destination.parent.resolve() != destination.parent
        or destination.is_symlink()
        or (destination.exists() and destination not in retiring)
    ):
        raise host.InputError(
            "target", "The Active SPEC destination already exists."
        )


def _write_activation(
    selection,
    selected,
    path,
    digest,
    plans,
    destination,
    candidate,
    atom_id,
    version,
):
    archived = _archive_replacements(selection, plans, selected)
    if archived["outcome"] != "completed":
        return archived
    with host.bind_query_reader(None):
        written = host.common.write_destination(
            selection.root, destination, candidate
        )
        recorded = archived["effects"] + written.effects
        if written.errors:
            return host.result(effects=recorded, errors=written.errors)
        removed = host.effects.remove(selection.root, path, digest)
    data = (
        {}
        if removed.errors
        else {
            "artifact": host.saved(
                selection, destination, atom_id, atom_id, version, "active"
            )
        }
    )
    return host.result(
        effects=recorded + removed.effects, errors=removed.errors, **data
    )
