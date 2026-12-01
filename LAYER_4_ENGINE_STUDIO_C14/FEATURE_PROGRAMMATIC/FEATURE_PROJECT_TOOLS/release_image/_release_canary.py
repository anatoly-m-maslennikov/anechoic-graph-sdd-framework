"""Verify a candidate image against a disposable Project copy."""

from __future__ import annotations

import json
import os as os
import shutil
import re
import subprocess
import sys
from tempfile import mkdtemp
import time
from pathlib import Path
from urllib.request import ProxyHandler, build_opener

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared \
    import project_goal_filename  # fmt: skip

from ._release_canary_command import (
    _container_command,
    _initialize_project,
    _inspect_canary,
    _published_port,
)
from ._release_canary_mcp import _seed_canary, _staged_inventory
from ._canary_copy import _copy_tree
from ._canary_restart import (
    copy_database,
    require_startup_evidence,
    restart_checkpoint,
)
from ._release_canary_support import (
    CanaryError,
    _RUNTIME_SETTINGS as _RUNTIME_SETTINGS,
    _candidate_tag,
    _copy_runtime_settings as _copy_runtime_settings,
    _mcp_ready,
    _remove_canary_container,
    _remove_late_finder_metadata,
    _runtime_settings as _runtime_settings,
    _selection,
    _verify_manifest,
    _workspace,
)
from .release_image__shared import (
    image_timeout,
)

_HTTP = build_opener(ProxyHandler({}))


def verify_candidate_image(
    root: Path,
    package: Path,
    image: str,
    *,
    run_id: str,
    selection: dict,
    skip_archives=False,
    dev_report=None,
) -> str:
    """Start the immutable image and verify that MCP serves a real query."""
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
        raise CanaryError("local-release-canary-image-invalid")
    staging = _workspace(root, package, run_id)
    selection = dict(_selection(selection))
    _verify_manifest(root, selection)
    checkpoint = None
    if dev_report:
        checkpoint = restart_checkpoint(
            *dev_report, root, run_id, selection["project_prefix"]
        )
    for attempt in sorted(staging.glob("canary-attempt-*")):
        if not attempt.is_dir() or attempt.is_symlink():
            continue
        cidfile = attempt / "canary-container-id"
        if cidfile.is_file():
            _remove_canary_container(
                root,
                cidfile,
                run_id=run_id,
                image=image,
                failure=None,
                retry=True,
            )
            shutil.rmtree(attempt, onexc=_remove_late_finder_metadata)
    attempt = Path(mkdtemp(prefix="canary-attempt-", dir=staging))
    failure = None
    try:
        with _candidate_tag(root, attempt, image, run_id):
            return _verify_candidate_image(
                root,
                selection,
                package,
                attempt,
                image,
                run_id=run_id,
                skip_archives=skip_archives,
                **({"checkpoint": checkpoint} if checkpoint else {}),
            )
    except BaseException as error:
        failure = error
        raise
    finally:
        try:
            if not (attempt / "canary-container-id").exists():
                shutil.rmtree(attempt, onexc=_remove_late_finder_metadata)
        except Exception as error:
            if failure is None:
                raise
            failure.add_note(f"Canary attempt cleanup failed: {error}")


def _verify_candidate_image(
    root: Path,
    selection,
    package: Path,
    attempt: Path,
    image: str,
    *,
    run_id: str,
    skip_archives=False,
    checkpoint=None,
) -> str:
    project = attempt / "canary-project"
    cidfile = attempt / "canary-container-id"
    if "," in str(project):
        raise CanaryError("local-release-canary-path-invalid")
    try:
        _start_canary_container(
            root,
            selection,
            package,
            project,
            cidfile,
            image,
            skip_archives=skip_archives,
            **({"checkpoint": checkpoint} if checkpoint else {}),
        )
        container, port = _published_container(root, cidfile)
        endpoint = _await_canary(
            root,
            container,
            port,
            query_enabled=selection["query_enabled"],
            manifest_ref=selection.get("manifest_ref"),
            seed_ref=selection.get("seed_ref"),
            inventory=_staged_inventory(project, selection)
            if selection.get("seed_ref")
            else None,
        )
        require_startup_evidence(
            root, container, reused_database=bool(checkpoint)
        )
        return endpoint
    except subprocess.SubprocessError as error:
        raise CanaryError("local-release-canary-command-failed") from error
    finally:
        _remove_canary_container(
            root, cidfile, run_id=run_id, image=image, failure=sys.exception()
        )


def _published_container(root, cidfile):
    container = cidfile.read_text().strip()
    if not re.fullmatch(r"[0-9a-f]{64}", container):
        raise CanaryError("local-release-canary-container-invalid")
    return container, _published_port(root, container, image_timeout(30))


def _stage_canary_project(root, project, selection, *, skip_archives=False):
    control = project / selection["control_root"]
    _copy_tree(
        root / selection["control_root"], control, skip_archives=skip_archives
    )
    manifest = root / selection["manifest_path"]
    root_atoms = [manifest] if manifest.parent == root else []
    root_atoms.extend(
        path for path in root.iterdir() if project_goal_filename(path.name)
    )
    for source in root_atoms:
        destination = project / source.name
        if (
            source.is_symlink()
            or not source.is_file()
            or destination.exists()
            or destination.is_symlink()
        ):
            raise CanaryError("canary-copy-unsafe")
        shutil.copyfile(source, destination)
    _copy_runtime_settings(root, project, selection)
    if "seed_ref" not in selection:
        selection["seed_ref"] = _seed_canary(
            control, selection["project_prefix"]
        )
    _verify_manifest(project, selection)


def _start_canary_container(
    root: Path,
    selection: dict,
    package: Path,
    project: Path,
    cidfile: Path,
    image: str,
    *,
    skip_archives=False,
    checkpoint=None,
) -> None:
    _copy_tree(package, project)
    source = root
    if checkpoint:
        source, selection["seed_ref"] = checkpoint
    _stage_canary_project(
        source,
        project,
        selection,
        skip_archives=skip_archives and not checkpoint,
    )
    if checkpoint:
        copy_database(source, project)
    _initialize_project(root, project, image_timeout(30))
    command = _container_command(project, cidfile, image, selection)
    subprocess.run(
        command,
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        timeout=image_timeout(30),
    )


def _await_canary(
    root: Path,
    container: str,
    port: int,
    *,
    query_enabled: bool,
    manifest_ref: str | None = None,
    seed_ref: str | None = None,
    inventory=None,
) -> str:
    base = f"http://127.0.0.1:{port}"
    while True:
        state = None
        try:
            with _HTTP.open(
                base + "/anechoic/health",
                timeout=3,
            ) as response:
                state = json.load(response).get("state")
                if state == "degraded":
                    raise CanaryError("local-release-canary-health-degraded")
        except OSError, ValueError:
            pass
        running, health = _inspect_canary(root, container, image_timeout(30))
        if not running:
            raise CanaryError("local-release-canary-container-exited")
        if health not in ("starting", "healthy", "unhealthy") or (
            state == "ready" and health == "unhealthy"
        ):
            raise CanaryError("local-release-canary-docker-health-failed")
        if state == "ready" and health == "healthy":
            break
        time.sleep(2)
    _await_evidence(
        root,
        container,
        port,
        query_enabled,
        manifest_ref,
        seed_ref,
        inventory,
    )
    return base + "/anechoic/mcp"


def _await_evidence(
    root,
    container,
    port,
    query_enabled,
    manifest_ref,
    seed_ref,
    inventory=None,
):
    if not query_enabled:
        raise CanaryError("local-release-canary-query-disabled")
    while True:
        result = _mcp_ready(
            port,
            None,
            query_enabled=True,
            manifest_ref=manifest_ref,
            seed_ref=seed_ref,
            **({"inventory": inventory} if inventory is not None else {}),
        )
        if result == "ready":
            break
        if result == "tools-unavailable":
            raise CanaryError(
                "local-release-canary-evidence-tools-unavailable"
            )
        if result == "inventory-mismatch":
            raise CanaryError("local-release-canary-inventory-mismatch")
        if result != "pending":
            raise CanaryError("local-release-canary-mcp-evidence-failed")
        running, health = _inspect_canary(root, container, image_timeout(30))
        if not running or health == "unhealthy":
            raise CanaryError("local-release-canary-docker-health-failed")
        time.sleep(2)
