"""Analyze only facts staged with a committed Realization Graph."""

from contextlib import closing
import json
import sys

from .architecture_client import _request, measure_code, open_analysis
from ..STATE_ANALYSIS.STATE_ANALYSIS__shared import check_state_inputs


def _state(inputs):
    rows = check_state_inputs(inputs)
    if any(row[-1] == "Lean check failed" for row in rows):
        raise RuntimeError("Lean check failed")
    return rows


def main():
    inputs = json.load(sys.stdin)
    if set(inputs) == {"state", "sizes", "specs"}:
        with closing(open_analysis()) as analysis:
            metrics = _request(
                analysis,
                "component_rows",
                sizes=inputs["sizes"],
                specs=inputs["specs"],
            )
        json.dump(
            {"measurements": metrics, "state": _state(inputs["state"])},
            sys.stdout,
        )
        return
    graph = inputs["graph"]
    with closing(open_analysis()) as analysis:
        code = measure_code(
            graph["nodes"],
            graph["test_edges"],
            graph["component_paths"],
            graph["sizes"],
            graph["test_assets"],
            analysis=analysis,
        )
    state = _state(graph["state"])
    json.dump(
        {
            "code": code,
            "bindings": graph["bindings"],
            "specs": inputs["specs"],
            "state": state,
        },
        sys.stdout,
    )


if __name__ == "__main__":
    main()
