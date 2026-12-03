"""Validate and route C115 rebuilds using the bound publication owner."""

import re

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read import KernelReadError
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write import KernelWriteError
from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.framing import CAPTURE_PART_BYTES
from FEATURE_PROGRAMMATIC.kernel_http_contract.kernel_http_contract__shared import (
    StaleProjectionBasis,
    WorkbenchUnavailableError,
)

_NO_UPLOAD_ALLOWANCE = object()


def _checked_rebuild_allowance(allowance, basis, capture, graph, catalog):
    if allowance is _NO_UPLOAD_ALLOWANCE:
        return None
    if (
        not isinstance(allowance, dict)
        or set(allowance)
        != {
            "basis_sha256",
            "max_bytes",
            "max_parts",
            "part_bytes",
            "graph_encoding",
        }
        or basis.get("scope") != "all"
        or basis.get("resolved_target") != "all"
        or basis.get("target") not in ("all", "main.all")
        or basis.get("has_capture") is not True
        or basis.get("has_graph") is not True
        or basis.get("catalog_generation") != catalog
        or type(basis.get("atom_epoch")) is not int
        or type(basis.get("graph_epoch")) is not int
        or capture is None
        or graph is None
        or allowance["graph_encoding"] != "chunked_base64_v1"
        or type(allowance["part_bytes"]) is not int
        or allowance["part_bytes"] != CAPTURE_PART_BYTES
        or type(allowance["max_bytes"]) is not int
        or allowance["max_bytes"] <= 8192 * CAPTURE_PART_BYTES
        or type(allowance["max_parts"]) is not int
        or allowance["max_parts"]
        != (allowance["max_bytes"] + CAPTURE_PART_BYTES - 1)
        // CAPTURE_PART_BYTES
        or not isinstance(allowance["basis_sha256"], str)
        or re.fullmatch(r"[0-9a-f]{64}", allowance["basis_sha256"]) is None
    ):
        raise WorkbenchUnavailableError(
            "Invalid C115 rebuild upload allowance"
        )
    return {
        "target": basis["target"],
        **{
            key: allowance[key]
            for key in ("basis_sha256", "max_bytes", "max_parts")
        },
    }


def rebuild_basis(owner, target):
    try:
        result = owner._rebuild_basis.rebuild_basis(target)
        if "upload_allowance" in result:
            basis = result.get("basis")
            if not isinstance(basis, dict) or basis.get("target") != target:
                raise WorkbenchUnavailableError(
                    "C115 rebuild upload target changed"
                )
        return result
    except KernelReadError as error:
        if error.code == "value_error":
            raise ValueError(str(error)) from error
        raise WorkbenchUnavailableError(str(error)) from error


def publish_rebuild(
    owner,
    source,
    submission,
    *,
    capture,
    graph,
    watcher_receipt=None,
    upload_allowance=_NO_UPLOAD_ALLOWANCE,
):
    if graph is not None:
        if (
            owner._graph_options is None
            or graph["options"] != owner._graph_options
        ):
            raise WorkbenchUnavailableError(
                "Rebuild Graph options differ from the Runtime pin"
            )
        graph = {**graph, "options": owner.binding.realization_options}
    basis = submission["basis"]
    target = basis["resolved_target"]
    allowance = _checked_rebuild_allowance(
        upload_allowance, basis, capture, graph, owner.catalog_id
    )
    facts = None
    if watcher_receipt is not None and target not in {
        "change_log",
        "import_edges",
    }:
        raise WorkbenchUnavailableError(
            "Invalid watcher reconciliation target"
        )
    if target in {"all", "change_log", "live_runs", "runtime_diagnostics"}:
        facts = owner._observations(
            owner.instance,
            basis["catalog_generation"],
            basis["atom_epoch"],
            target,
        )
    if (
        watcher_receipt is not None
        and target == "change_log"
        and (
            facts.get("basis")
            != (
                owner.instance,
                owner.catalog_id,
                basis["atom_epoch"],
                "change_log",
            )
            or facts.get("watcher", (None,))[0] != "snapshot"
        )
    ):
        raise WorkbenchUnavailableError(
            "Verified watcher snapshot is unavailable"
        )
    try:
        return owner._publish(
            source,
            "rebuild_publication",
            capture,
            submission,
            graph=graph,
            rebuild_target=basis["target"],
            facts=facts,
            allowance=allowance,
            watcher_commit=watcher_receipt is not None,
        )
    except KernelWriteError as error:
        code = None if error.outcome_unknown else error.receipt.get("code")
        if code == "stale_projection_basis":
            raise StaleProjectionBasis(str(error)) from error
        if code == "value_error":
            raise ValueError(str(error)) from error
        raise WorkbenchUnavailableError(str(error)) from error
