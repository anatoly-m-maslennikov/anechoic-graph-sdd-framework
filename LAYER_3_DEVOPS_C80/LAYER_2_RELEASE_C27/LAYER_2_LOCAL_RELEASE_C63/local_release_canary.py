"""Canary selection and endpoint evidence for Local Release."""

from __future__ import annotations

import json
import re

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    LocalReleaseError,
)


def canary_arguments(
    root, package, selection, run_id, canary_root, settings_sha256
):
    project = canary_root or root
    project_mcp = selection.parameters.get("project_mcp", {})
    blacklist = (
        project_mcp.get("tool_blacklist", ())
        if isinstance(project_mcp, dict)
        else None
    )
    if not isinstance(blacklist, (tuple, list)) or any(
        not isinstance(name, str) for name in blacklist
    ):
        raise LocalReleaseError("local-release-canary-selection-invalid")
    handoff = {
        "control_root": selection.control_relative.as_posix(),
        "manifest_path": selection.manifest_path.relative_to(
            project
        ).as_posix(),
        "manifest_ref": selection.manifest_ref,
        "manifest_sha256": selection.manifest_sha256,
        "project_name": selection.project_name,
        "project_prefix": selection.project_prefix,
        "query_enabled": "query_run" not in blacklist,
    }
    if project != root:
        if settings_sha256 is not None and (
            not isinstance(settings_sha256, str)
            or re.fullmatch(r"[0-9a-f]{64}", settings_sha256) is None
        ):
            raise LocalReleaseError("local-release-canary-selection-invalid")
        handoff["runtime_settings_sha256"] = settings_sha256
    arguments = (
        "--canary-package",
        str(package),
        "--run-id",
        run_id,
        "--canary-selection",
        json.dumps(handoff, sort_keys=True),
    )
    if project != root:
        arguments += ("--canary-project-root", str(project))
    return arguments


def canary_endpoint(output):
    observed = re.findall(
        (
            "(?m)^ANECHOIC_CANARY_ENDPOINT (http://127\\.0\\.0\\.1:([1-9][0-9]"
            "{0,4})/anechoic/mcp)$"
        ),
        output,
    )
    if len(observed) != 1 or int(observed[0][1]) > 65535:
        raise LocalReleaseError("local-release-canary-endpoint-invalid")
    return observed[0][0]
