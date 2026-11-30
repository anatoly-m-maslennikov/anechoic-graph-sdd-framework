"""Call an attested Model generation in the Spec Engine process."""

from contextlib import contextmanager
from types import SimpleNamespace

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
    sources.inventory.inventory__shared import json_value  # fmt: skip
from .json_line_client import JsonLineClient

_MODEL_RUNTIME = (
    "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51."
    "FEATURE_MODEL_VALIDATION.model_runtime__pub"
)


class ModelBinding:
    def __init__(self, client, generation_pin):
        self._client = client
        self.generation_pin = generation_pin
        _, fingerprint, _ = generation_pin
        facts = self._call("describe")
        if facts["fingerprint"] != fingerprint:
            raise ValueError("model hash mismatch")
        self.fingerprint = fingerprint
        self.relation_types = frozenset(facts["relation_types"])
        self.inverses = facts["inverses"]
        self.requires_atom_state = facts["requires_atom_state"]
        self.requires_atom_header = facts["requires_atom_header"]
        self.ticket_labels = tuple(facts["ticket_labels"])
        self.status_domains = {
            family: set(values)
            for family, values in facts["status_domains"].items()
        }

    def _call(self, name, *args):
        reply = self._client.request(
            {"operation": name, "args": json_value(args)}
        )
        if isinstance(reply, dict):
            if set(reply) == {"result"}:
                return reply["result"]
            if set(reply) == {"error"} and isinstance(reply["error"], str):
                raise ValueError(reply["error"])
        raise RuntimeError("Invalid Model binding response")

    def declares_summary(self, name):
        return self._call("declares_summary", name)

    def validate_manifest(self, fields, component_id):
        return SimpleNamespace(
            **self._call("validate_manifest", fields, component_id)
        )

    def project_spec_template(self, template):
        result = self._call("project_spec_template", template)
        return tuple(result) if result is not None else None

    def validate_project_spec(self, template, header, owner_id, body=None):
        self._call("validate_project_spec", template, header, owner_id, body)


@contextmanager
def open_model_binding(generation, fingerprint, descriptor_sha256):
    pin = (str(generation), fingerprint, descriptor_sha256)
    client = JsonLineClient(_MODEL_RUNTIME, *pin, name="Model binding")
    try:
        yield ModelBinding(client, pin)
    finally:
        client.close()


@contextmanager
def open_serialized_model_binding(descriptor):
    """Bind the admitted inline descriptor through the Model process."""
    client = JsonLineClient(
        _MODEL_RUNTIME, "--serialized", name="Model binding"
    )
    try:
        reply = client.request(
            {"operation": "bind_serialized", "args": [descriptor]}
        )
        if reply != {"result": None}:
            message = reply.get("error") if isinstance(reply, dict) else None
            raise ValueError(message or "Invalid serialized Model response")
        yield ModelBinding(client, (None, descriptor["model_sha256"], None))
    finally:
        client.close()
