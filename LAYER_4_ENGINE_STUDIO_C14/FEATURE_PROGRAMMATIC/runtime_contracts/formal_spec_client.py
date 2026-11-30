"""Call an operation owned by the Spec Engine process."""

from contextlib import closing

from .json_line_client import JsonLineClient


def formal_spec_request(operation, **arguments):
    with closing(
        JsonLineClient(
            "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.formal_runtime",
            name="Formal specification",
        )
    ) as client:
        reply = client.request(
            {"operation": operation, "arguments": arguments}
        )
    if isinstance(reply, dict):
        if set(reply) == {"result"} and isinstance(reply["result"], dict):
            return reply["result"]
        if set(reply) == {"error"} and isinstance(reply["error"], str):
            raise ValueError(reply["error"])
    raise RuntimeError("Invalid formal specification response")
