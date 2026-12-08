"Direct local replacement workflow for the Project-owned framework release."

from __future__ import annotations

from collections.abc import Callable
from functools import partial
import os
from pathlib import Path
import subprocess
from typing import Any, Literal

from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (
    LocalReleaseError,
    _RUN_ID,
    _git_checkpoint,
    _installation_lock,
    _project_path,
    _root,
)
from LAYER_1_BUILD_IMAGE_C81.input_selection.input_selection__shared import (
    read_release_selection,
)
from release_runtime_settings.release_runtime_settings__shared import (
    runtime_timeout,
)

from .local_release_delivery import abort_lock
from .local_release_reports import failure_path
from .local_release_runner import LocalReleaseRun
from .local_release_state import (
    _RUNS,
    _checked,
    _current_delivery,
    _delivery_record,
    _read,
    abort_request_path,
    atomic_write,
    release_phases,
)
from .prepare_local import prepare_local as _prepare_scoped


def prepare_local(
    project_root, *, run_id, base=None, changed_paths=None, port=None
):
    if base is not None:
        return _prepare_scoped(
            project_root,
            run_id=run_id,
            base=base,
            changed_paths=changed_paths,
            port=port,
        )
    if (
        not isinstance(run_id, str)
        or len(run_id) > 96
        or not _RUN_ID.fullmatch(run_id)
    ):
        raise LocalReleaseError("prepare-local-run-id-invalid")
    root = _root(project_root)
    try:
        selection = read_release_selection(root)
    except ValueError as error:
        raise LocalReleaseError(
            "local-release-project-selection-invalid"
        ) from error
    with _installation_lock(root, selection):
        path = _project_path(
            root, _RUNS / run_id / "state.json", label="release-journal"
        )
        if path.exists():
            raise LocalReleaseError("local-release-run-id-exists")
        head = _checkpoint_source(root)
        return _prepare_scoped(
            root, run_id=run_id, base=head, changed_paths=()
        )


def _checkpoint_source(root):
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("GIT_")
    }
    git = partial(
        subprocess.run,
        env=env,
        text=True,
        capture_output=True,
        check=False,
        timeout=runtime_timeout("work"),
    )
    top = git(("git", "rev-parse", "--show-toplevel"), cwd=root)
    if top.returncode or Path(top.stdout.strip()).resolve() != root:
        raise LocalReleaseError("local-release-source-not-git-root")
    return _git_checkpoint(
        root,
        lambda argv, cwd: git(argv, cwd=cwd),
        "validate inputs",
        (".",),
        None,
    )


def run_local_release(
    project_root: Path | str,
    *,
    run_id: str | None,
    runner: Callable[[tuple[str, ...], Path], Any] | None = None,
    test_modules: tuple[str, ...] | None = None,
    image_mode: str | None = None,
    private_builder: dict[str, str] | None = None,
    resume: bool = False,
    functional_suite: Literal["off", "full", "fast"] | None = None,
    started_at: float | None = None,
    mode: Literal["release", "status", "prepare", "abort"] = "release",
) -> dict[str, object]:
    """Start, continue, inspect or prepare a Local Release."""
    if mode in {"status", "abort"}:
        try:
            return _control_run(_root(project_root), run_id, mode)
        except LocalReleaseError as error:
            return {"outcome": "failed", "run_id": run_id, "error": str(error)}
    if mode == "prepare":
        from .prepare_test_environment import prepare_test_environment

        return prepare_test_environment(project_root)
    if mode != "release":
        raise LocalReleaseError("local-release-mode-invalid")
    try:
        release = LocalReleaseRun(
            project_root,
            run_id,
            runner,
            test_modules,
            image_mode,
            resume=resume,
            **(
                {"private_builder": private_builder}
                if private_builder is not None
                else {}
            ),
            functional_suite=functional_suite,
            started_at=started_at,
        )
    except LocalReleaseError as error:
        if str(error) != "local-release-project-selection-invalid":
            raise
        return {
            "outcome": "failed",
            "failed_step": "validate_project_selection",
            "error_type": "LocalReleaseError",
            "error": "local-release-project-selection-invalid",
            "effects": [],
        }
    return release.run()


def _open_run_id(root, delivery):
    runs = _project_path(root, _RUNS, label="resume-journal")
    ids = []
    for path in sorted(runs.glob("*/state.json")):
        run_id = path.parent.name
        data = _checked(
            _read(
                _project_path(
                    root, path.relative_to(root), label="resume-journal"
                )
            ),
            run_id,
        )
        if (
            data["binding"][:1] == [str(root)]
            and not data.get("result")
            and (not delivery or _current_delivery(data, delivery))
        ):
            ids.append(run_id)
    if len(ids) != 1:
        raise LocalReleaseError(
            "local-release-select-run: " + (", ".join(ids) or "no open run")
        )
    return ids[0]


def _control_run(root, run_id, mode):
    _, delivery = _delivery_record(root)
    if run_id is None:
        run_id = _open_run_id(root, delivery)
    if not isinstance(run_id, str) or _RUN_ID.fullmatch(run_id) is None:
        raise LocalReleaseError("local-release-run-id-invalid")
    path = _project_path(
        root, _RUNS / run_id / "state.json", label="resume-journal"
    )
    if not path.exists():
        return {
            "outcome": "failed",
            "run_id": run_id,
            "error": "local-release-resume-run-missing",
        }
    data = _checked(_read(path), run_id)
    if data["binding"][:1] != [str(root)]:
        raise LocalReleaseError("local-release-resume-binding-changed")
    if mode == "abort":
        return _request_abort(root, run_id, path)
    return _recorded_status(
        root, data, delivery, abort_request_path(root, path).exists()
    )


def _request_abort(root, run_id, journal_path):
    with abort_lock(root, journal_path):
        data = _checked(_read(journal_path), run_id)
        _, delivery = _delivery_record(root)
        if data.get("result") or (
            delivery and not _current_delivery(data, delivery)
        ):
            raise LocalReleaseError("local-release-abort-run-closed")
        if (
            data.get("delivery") is not None
            or delivery.get("run_id") == run_id
        ):
            raise LocalReleaseError("local-release-abort-delivery-started")
        atomic_write(abort_request_path(root, journal_path), "abort\n")
    return {"outcome": "completed", "run_id": run_id, "abort_requested": True}


def _recorded_status(root, data, delivery, abort_requested):
    run_id = data["run_id"]
    failures = data.get("failures", [])
    latest = failures[-1] if failures else {}
    result = data.get("result") or {}
    report = result.get("receipt_path") or result.get("report_path")
    if report is None and latest:
        failure = failure_path(root, run_id)
        if failure.is_file():
            report = failure.relative_to(root).as_posix()
    pending = (p for p in release_phases(data) if p not in data["done"])
    return {
        "outcome": "completed",
        "run_id": run_id,
        "project_root": str(root),
        "working_phase": data.get("working"),
        "completed_phases": data["done"],
        "phase_seconds": data.get("phase_seconds", {}),
        "delivery_check_seconds": data.get("delivery_check_seconds", {}),
        "image_timings": data.get("image_timings", {}),
        "startup_timings": (data.get("evidence") or {}).get(
            "startup_timings", {}
        ),
        "next_phase": next(pending, None),
        "docker_context": data.get("docker_context"),
        "functional_suite": data.get("functional_suite", "full"),
        "source_root": (data.get("source_binding") or [None])[0],
        "source_revision": data.get("accepted_source_sha"),
        "delivery_started": data.get("delivery") is not None,
        "abort_requested": abort_requested,
        "image_id": data.get("image_id"),
        "canary_endpoint": data.get("canary"),
        "endpoint": data.get("endpoint"),
        "test_log_paths": data["logs"],
        "failure_count": len(failures),
        "last_failure": {
            key: latest.get(key)
            for key in ("phase", "error_type", "source_sha")
        }
        if latest
        else None,
        "release_outcome": result.get("outcome"),
        "report_path": report,
        "superseded": bool(delivery) and not _current_delivery(data, delivery),
    }
