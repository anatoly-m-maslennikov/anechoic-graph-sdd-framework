"""Create the updated bytes for a Draft carrier."""

from datetime import datetime, timezone
import json

import yaml

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.content__shared import (
    parse_carrier,
)

from ...common import InputError


def _draft_header(header, before, removals):
    node = yaml.compose(header, Loader=yaml.SafeLoader)
    fields = {key.value: value for key, value in node.value}
    state = fields["state"]
    timestamps = [
        value for key, value in state.value if key.value == "updated_at"
    ]
    if len(timestamps) != 1 or not isinstance(timestamps[0], yaml.ScalarNode):
        raise InputError(
            "target", "Draft requires a scalar updated_at timestamp."
        )
    relations = before.get("relations", {})
    if not isinstance(relations, dict):
        raise InputError("changes", "Draft relations are invalid.")
    relations = {
        k: list(v) if isinstance(v, list) else v for k, v in relations.items()
    }
    for item in removals:
        values = relations.get(item["type"])
        if not isinstance(values, list) or item["ref_id"] not in values:
            raise InputError(
                "changes", "Remove only relations authored on this Draft."
            )
        values.remove(item["ref_id"])
        if not values:
            del relations[item["type"]]
    return node, timestamps[0], relations


def candidate_bytes(raw, bounds, path, before, body, removals):
    header = raw[bounds[0] : bounds[1]].decode("utf-8")
    node, stamp, relations = _draft_header(header, before, removals)
    body_bytes = body.encode("utf-8")
    if not removals and body_bytes == raw[bounds[2] :]:
        return None
    updated = datetime.now(timezone.utc).isoformat()
    edits = [
        (stamp.start_mark.index, stamp.end_mark.index, json.dumps(updated))
    ]
    expected = dict(before)
    if removals:
        key, value = next(
            item for item in node.value if item[0].value == "relations"
        )
        start, end = key.start_mark.index, value.end_mark.index
        replacement = ""
        if relations:
            newline = "\n" if header[start:end].endswith("\n") else ""
            replacement = f"relations: {json.dumps(relations)}{newline}"
            expected["relations"] = relations
        else:
            del expected["relations"]
        edits.append((start, end, replacement))
    expected["state"] = {**before["state"], "updated_at": updated}
    for start, end, value in sorted(edits, reverse=True):
        header = header[:start] + value + header[end:]
    candidate = (
        raw[: bounds[0]]
        + header.encode("utf-8")
        + raw[bounds[1] : bounds[2]]
        + body_bytes
    )
    if parse_carrier(candidate, path).metadata != expected:
        raise InputError(
            "changes", "The Draft header cannot be updated safely."
        )
    return candidate, updated
