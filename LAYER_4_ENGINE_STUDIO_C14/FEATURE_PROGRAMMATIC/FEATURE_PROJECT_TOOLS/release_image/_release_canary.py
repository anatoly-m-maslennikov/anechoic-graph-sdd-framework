"""Verify a candidate image against a disposable Project copy."""

from __future__ import annotations

from hashlib import sha256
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
from ._release_canary_support import (
    CanaryError,
    _candidate_tag,
    _mcp_ready,
    _remove_late_finder_metadata,
    _report_canary_logs,
    _runtime_settings,
    _selection,
    _verify_manifest,
    _workspace,
)
from .release_image__shared import (
    image_timeout,
)

_RUNTIME_SETTINGS = Path(".anechoic_runtime/anechoic_runtime_settings.toml")
_RUNTIME_SETTINGS_LIMIT = 65536


_HTTP = build_opener(ProxyHandler({}))


def _copy_runtime_settings(root: Path, project: Path, selection: dict) -> None:
    data = _runtime_settings(root)
    observed = sha256(data).hexdigest() if data is not None else None
    if (
        "runtime_settings_sha256" in selection
        and observed != selection["runtime_settings_sha256"]
    ):
        raise CanaryError("local-release-canary-runtime-settings-changed")
    destination = project / _RUNTIME_SETTINGS
    if (
        destination.parent.is_symlink()
        or destination.exists()
        or destination.is_symlink()
    ):
        raise CanaryError("local-release-canary-runtime-settings-unsafe")
    if data is not None:
        destination.parent.mkdir(exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(data)


def verify_candidate_image(
    root: Path,
    package: Path,
    image: str,
    *,
    run_id: str,
    selection: dict,
    skip_archives=False,
) -> str:
    """Start the immutable image and verify that MCP serves a real query."""
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
        raise CanaryError("local-release-canary-image-invalid")
    staging = _workspace(root, package, run_id)
    selection = dict(_selection(selection))
    _verify_manifest(root, selection)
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
                skip_archives=skip_archives,
            )
    except BaseException as error:
        failure = error
        raise
    finally:
        try:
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
    skip_archives=False,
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
        )
        container = cidfile.read_text().strip()
        if not re.fullmatch(r"[0-9a-f]{64}", container):
            raise CanaryError("local-release-canary-container-invalid")
        port = _published_port(root, container, image_timeout(30))
        return _await_canary(
            root,
            container,
            port,
            query_enabled=selection["query_enabled"],
            manifest_ref=selection.get("manifest_ref"),
            seed_ref=selection.get("seed_ref"),
            inventory=_staged_inventory(project, selection)
            if selection.get("seed_ref")
            else None,
            skip_archives=skip_archives,
        )
    except subprocess.SubprocessError as error:
        raise CanaryError("local-release-canary-command-failed") from error
    finally:
        _remove_canary_container(root, cidfile, failure=sys.exception())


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
    selection["seed_ref"] = _seed_canary(
        control, selection["project_prefix"], skip_archives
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
) -> None:
    _copy_tree(package, project)
    _stage_canary_project(
        root, project, selection, skip_archives=skip_archives
    )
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
    skip_archives: bool = False,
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
        skip_archives,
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
    skip_archives,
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
            skip_archives=skip_archives,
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


def _remove_canary_container(
    root: Path, cidfile: Path, *, failure: BaseException | None
) -> None:
    if cidfile.is_file():
        container = cidfile.read_text().strip()
        if re.fullmatch(r"[0-9a-f]{64}", container):
            if isinstance(failure, CanaryError):
                _report_canary_logs(root, container)
            try:
                subprocess.run(
                    ["docker", "rm", "-f", "-v", container],
                    cwd=root,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=image_timeout(30),
                )
            except (OSError, subprocess.SubprocessError) as error:
                if failure is None:
                    raise CanaryError(
                        "local-release-canary-cleanup-failed"
                    ) from error
                failure.add_note(
                    f"Canary container {container} cleanup failed."
                )
