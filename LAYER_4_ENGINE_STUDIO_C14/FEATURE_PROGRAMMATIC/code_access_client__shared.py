"""Transport for Code Access checks on captured Realization source facts."""

from contextlib import closing
from dataclasses import asdict

from .json_line_client__shared import JsonLineClient


_CODE_ACCESS_RUNTIME = (
    "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51."
    "FEATURE_MODEL_VALIDATION.access.code_access_runtime__pub"
)


def _access_ownership(ownership):
    if ownership is None:
        return None
    entries = {
        identity: entry
        | {
            "fields": {
                key: entry["fields"].get(key)
                for key in ("boundaries", "layer")
            }
        }
        for identity, entry in ownership.entries.items()
    }
    return {"entries": entries, "by_path": ownership.by_path}


def check_realization_access(ownership, sources, occurrences=()):
    with closing(
        JsonLineClient(_CODE_ACCESS_RUNTIME, name="Code Access")
    ) as client:
        response = client.request(
            {
                "ownership": _access_ownership(ownership),
                "paths": list(sources),
                "occurrences": [
                    asdict(occurrence) for occurrence in occurrences
                ],
            },
            json_default=dict,
        )
    if isinstance(response, dict):
        if set(response) == {"result"} and isinstance(
            response["result"], list
        ):
            return [tuple(row) for row in response["result"]]
        if set(response) == {"error"} and isinstance(response["error"], str):
            raise ValueError(response["error"])
    raise RuntimeError("Invalid Code Access response")
