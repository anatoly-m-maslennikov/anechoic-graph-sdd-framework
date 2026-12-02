"""Call the Architecture Analysis Runtime on captured Graph inputs."""

from contextlib import closing

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    JsonLineClient,
)


def open_analysis():
    return JsonLineClient(
        "FEATURE_PROGRAMMATIC.ARCHITECTURE_ANALYSIS_C73.analysis_worker",
        name="Architecture Analysis",
    )


def _request(client, operation, **arguments):
    reply = client.request({"operation": operation, "arguments": arguments})
    if isinstance(reply, dict):
        if set(reply) == {"result"} and isinstance(reply["result"], list):
            return reply["result"]
        if set(reply) == {"error"} and isinstance(reply["error"], str):
            raise ValueError(reply["error"])
    raise RuntimeError("Invalid Architecture Analysis response")


def read_python_code_units(texts, imports, *, analysis):
    sites = {
        path: [
            [line, name, target] for (line, name), target in entries.items()
        ]
        for path, entries in imports.items()
        if path in texts
    }
    result = _request(
        analysis, "python_code_units", texts=texts, imports=sites
    )
    if len(result) != 2 or any(not isinstance(rows, list) for rows in result):
        raise RuntimeError("Invalid Python Code Unit response")
    units, calls = result
    return [tuple(row) for row in units], [tuple(row) for row in calls]


def python_code_units(texts, imports):
    with closing(open_analysis()) as analysis:
        return read_python_code_units(texts, imports, analysis=analysis)


def measure_code(
    nodes, test_edges, component_paths, sizes, test_assets, *, analysis
):
    return _request(
        analysis,
        "code_rows",
        nodes=nodes,
        test_edges=test_edges,
        component_paths=component_paths,
        sizes=sizes,
        test_assets=test_assets,
    )
