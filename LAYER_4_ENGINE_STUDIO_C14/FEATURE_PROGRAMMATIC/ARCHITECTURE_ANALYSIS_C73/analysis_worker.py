"""Analyze captured source and Graph measurements in the C73 process."""

import json
import sys

from FEATURE_PROGRAMMATIC.realization_contracts.source_graph.source_graph__shared import (
    python_code_units,
)

from .CODE_AND_SPEC_METRICS_C76.metrics__shared import code_rows


def _dispatch(request):
    if (
        not isinstance(request, dict)
        or set(request) != {"operation", "arguments"}
        or not isinstance(request["arguments"], dict)
    ):
        raise ValueError("Invalid Architecture Analysis request")
    operation, args = request["operation"], request["arguments"]
    if operation == "component_rows" and set(args) == {"sizes", "specs"}:
        sizes, specs = args["sizes"], args["specs"]
        if (
            not isinstance(sizes, dict)
            or not isinstance(specs, dict)
            or set(sizes) != set(specs)
        ):
            raise ValueError("Invalid Component inputs")
        result = []
        for component, values in sizes.items():
            spec = specs[component]
            if (
                not isinstance(component, str)
                or not isinstance(values, list)
                or len(values) != 6
                or not isinstance(spec, list)
                or len(spec) != 3
                or any(
                    type(value) is not int or value < 0
                    for value in values + spec
                )
            ):
                raise ValueError("Invalid Component measurements")
            result.append([component, *spec, *values])
        return result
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
