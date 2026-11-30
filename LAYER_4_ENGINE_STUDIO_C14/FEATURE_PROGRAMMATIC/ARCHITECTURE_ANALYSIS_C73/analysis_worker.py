"""Analyze captured source and Graph measurements in the C73 process."""

import json
import sys

from .CODE_AND_SPEC_METRICS_C76.metrics__shared import code_rows
from .IMPLEMENTATION_VERIFICATION_C74.source_analysis.code_units__shared import (
    python_code_units,
)


def _dispatch(request):
    if (
        not isinstance(request, dict)
        or set(request) != {"operation", "arguments"}
        or not isinstance(request["arguments"], dict)
    ):
        raise ValueError("Invalid Architecture Analysis request")
    operation, args = request["operation"], request["arguments"]
    if operation == "code_rows" and set(args) == {
        "nodes",
        "test_edges",
        "component_paths",
        "sizes",
        "test_assets",
    }:
        return code_rows(**args)
    if operation == "python_code_units" and set(args) == {"texts", "imports"}:
        imports = {
            path: {(line, name): target for line, name, target in sites}
            for path, sites in args["imports"].items()
        }
        return python_code_units(args["texts"], imports)
    raise ValueError("Invalid Architecture Analysis request")


def main():
    for line in sys.stdin.buffer:
        try:
            response = {"result": _dispatch(json.loads(line))}
        except (ValueError, TypeError, KeyError, AttributeError) as error:
            response = {"error": str(error)}
        print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
