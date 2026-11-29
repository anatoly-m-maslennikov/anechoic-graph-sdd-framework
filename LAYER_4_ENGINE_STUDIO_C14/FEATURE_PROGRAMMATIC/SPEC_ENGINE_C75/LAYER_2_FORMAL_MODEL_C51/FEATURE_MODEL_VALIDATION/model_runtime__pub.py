"""Serve the admitted Model for one compiler generation."""

import argparse
from contextlib import ExitStack
from datetime import datetime
import json
from pathlib import Path
import sys

from .model_generation__pub import open_admitted_model


def _describe(model):
    return {
        "fingerprint": model.fingerprint,
        "relation_types": sorted(model.relation_types),
        "inverses": model.inverses,
        "requires_atom_state": model.requires_atom_state,
        "requires_atom_header": model.requires_atom_header,
        "ticket_labels": model.ticket_labels,
        "status_domains": {
            family: sorted(values)
            for family, values in model.status_domains.items()
        },
    }


def _validate_manifest(model, fields, component_id):
    if not isinstance(fields, dict):
        raise ValueError("Invalid Manifest fields")
    if "updated_at" in fields:
        fields = fields | {
            "updated_at": datetime.fromisoformat(fields["updated_at"])
        }
    manifest = model.validate_manifest(fields, component_id)
    return {
        "name": manifest.name,
        "prefix": manifest.prefix,
        "parameters": getattr(
            manifest, "parameters", fields.get("parameters", {})
        ),
    }


def _validate_project_spec(model, *args):
    model.validate_project_spec(*args)


def _operations(model):
    return {
        "describe": lambda: _describe(model),
        "declares_summary": model.declares_summary,
        "validate_manifest": lambda *args: _validate_manifest(model, *args),
        "project_spec_template": model.project_spec_template,
        "validate_project_spec": lambda *args: _validate_project_spec(
            model, *args
        ),
    }


def _request(operations, line):
    value = json.loads(line)
    if (
        not isinstance(value, dict)
        or set(value) != {"operation", "args"}
        or not isinstance(value["operation"], str)
        or value["operation"] not in operations
        or not isinstance(value["args"], list)
    ):
        raise ValueError("Invalid Model binding request")
    return operations[value["operation"]](*value["args"])


def _response(operations, line):
    try:
        return json.dumps(
            {"result": _request(operations, line)}, allow_nan=False
        )
    except (ValueError, TypeError, KeyError) as error:
        return json.dumps({"error": str(error)})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generation", type=Path)
    parser.add_argument("model_sha256")
    parser.add_argument("descriptor_sha256")
    args = parser.parse_args(argv)
    with ExitStack() as stack:
        operations = None
        for line in sys.stdin.buffer:
            if operations is None:
                try:
                    model = stack.enter_context(
                        open_admitted_model(
                            args.generation,
                            args.model_sha256,
                            args.descriptor_sha256,
                        )
                    )
                except (OSError, ValueError, TypeError, KeyError) as error:
                    print(json.dumps({"error": str(error)}), flush=True)
                    return 1
                operations = _operations(model)
            print(_response(operations, line), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
