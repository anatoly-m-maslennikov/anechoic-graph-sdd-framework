"""Build, replay, and revalidate the Realization Graph."""

import json
import sys
from pathlib import Path

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.sources__shared import (
    mark_startup_timing,
)
from FEATURE_PROGRAMMATIC.WORKERS_beta_C69.generation.worker_compile import (
    _BuildFailure,
    _run_job,
)
from FEATURE_PROGRAMMATIC.WORKERS_beta_C69.refresh.native_refresh import (
    artifact_inputs,
    digest,
    reusable_graph,
)

from .worker_compile import REALIZATION_GRAPH_MODULE

_GRAPH_BATCH_BYTES = 8 * 1024 * 1024


def _needs_batch(graph):
    total = 0
    for part in json.JSONEncoder(ensure_ascii=False).iterencode(graph):
        total += len(part.encode("utf-8"))
        if total > _GRAPH_BATCH_BYTES:
            return True
    return False


def _build_graph(
    binding, config, structure, *, replay_graph=False, graph_only=True
):
    if config is None:
        mark_startup_timing("realization_graph_ready", mode="disabled")
        return None
    payload = {
        "root": binding["root"],
        "config": config,
        "control_root": binding["control_root"],
        "structure": structure,
    }
    arguments = (("--watcher-replay",) if replay_graph else ()) + (
        ("--graph-only",) if graph_only else ()
    )
    try:
        graph = _run_job(REALIZATION_GRAPH_MODULE, payload, *arguments)
        mark_startup_timing("realization_graph_ready", mode="built")
        return graph
    except _BuildFailure as error:
        if error.graph_consistency is None:
            raise
        evidence = json.dumps(
            error.graph_consistency, ensure_ascii=True, separators=(",", ":")
        )
        if len(evidence) < 4096:
            print(
                "\nanechoic-realization-graph-restart " + evidence,
                file=sys.stderr,
            )
    try:
        graph = _run_job(REALIZATION_GRAPH_MODULE, payload, *arguments)
        mark_startup_timing("realization_graph_ready", mode="built")
        return graph
    except _BuildFailure as error:
        if error.graph_consistency is None:
            raise
        raise _BuildFailure(
            "realization_graph",
            f"{error} after one Realization Graph restart",
            graph_consistency=error.graph_consistency,
        ) from None


def _rebuild_graph(
    binding,
    config,
    structure,
    endpoints,
    *,
    watcher_guarded=False,
    replay_graph=False,
    domains=None,
    analysis=False,
):
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.\
        ADAPTERS_C30__shared import (
        prepare_generation_snapshot,
    )  # fmt: skip

    current_config, finish_snapshot = prepare_generation_snapshot(
        binding,
        include_hashes=True,
        watcher_guarded=watcher_guarded,
        domains=domains,
    )
    if current_config != config:
        return None
    graph = _build_graph(
        binding,
        config,
        structure,
        replay_graph=replay_graph,
        graph_only=not analysis,
    )
    if graph is None:
        return None
    snapshot, hashes = finish_snapshot(endpoints)
    return snapshot, graph, hashes


def _graph_only(binding, reuse, structure, guarded, force=False, output=None):
    if (
        reuse is None
        or reuse.graph_config is None
        or not isinstance(structure, dict)
    ):
        raise ValueError(
            "Graph-only capture requires reuse, graph config, and structure"
        )
    config = reuse.graph_config
    before = artifact_inputs(binding, config, watcher_guarded=guarded)
    if (
        before is None
        or before.get("manifest") != reuse.inputs.get("manifest")
        or before.get("carrier_schema") != reuse.inputs.get("carrier_schema")
    ):
        raise ValueError("Core artifact inputs changed before graph capture")
    if before == reuse.inputs and not force:
        mark_startup_timing("realization_graph_ready", mode="reused")
        return {"base_generation": reuse.base_generation, "unchanged": True}
    graph = _build_graph(binding, config, structure, graph_only=True)
    if (
        not reusable_graph(graph)
        or artifact_inputs(binding, config, watcher_guarded=guarded) != before
    ):
        raise ValueError("Graph inputs changed during capture")
    result = {
        "base_generation": reuse.base_generation,
        "graph_sha256": digest(graph),
        "reuse": {
            "inputs": before,
            "graph_config": config,
            "endpoints": reuse.endpoints,
        },
    }
    if output is not None and _needs_batch(graph):
        from .generation_batches import _write_generation_batches

        result["batch_artifact"] = _write_generation_batches(
            Path(output), {}, graph, {}
        )
    else:
        result["graph"] = graph
    return result


def _analysis_only(
    binding, reuse, structure, guarded, domains, inputs, output=None
):
    if (
        reuse is None
        or reuse.graph_config is None
        or not isinstance(structure, dict)
    ):
        raise ValueError("Analysis requires an admitted Graph basis")
    if not isinstance(inputs, dict) or set(inputs) != {"graph", "specs"}:
        raise ValueError("Committed analysis inputs are unavailable")
    result = _run_job(
        "FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE."
        "FEATURE_IMPORT_GRAPH_C61.analysis.deferred_analysis",
        inputs,
    )
    if output is not None and _needs_batch(result):
        from .generation_batches import _write_generation_batches

        artifact = _write_generation_batches(
            Path(output),
            {"spec_sizes": result["specs"]},
            {
                "analysis_code": result["code"],
                "analysis_bindings": result["bindings"],
                "state_effect_findings": result["state"],
            },
            {},
        )
        return {"batch_artifact": artifact}
    return result
