"""Shared release CLI environment and project validation."""

from contextlib import contextmanager
import os
from pathlib import Path
import sys


@contextmanager
def _engine_environment(engine):
    if engine is None:
        yield
        return
    saved = {
        key: os.environ.get(key) for key in ("DOCKER_CONTEXT", "DOCKER_HOST")
    }
    docker_context = "desktop-linux" if sys.platform == "darwin" else "default"
    os.environ["DOCKER_CONTEXT"] = (
        "orbstack" if engine == "orbstack" else docker_context
    )
    os.environ.pop("DOCKER_HOST", None)
    try:
        yield
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def _project_root(supplied):
    root = supplied.resolve(strict=True)
    if supplied.is_symlink() or not root.is_dir() or root == Path(root.anchor):
        raise ValueError("release-project-root-invalid")
    return root


def _invalid_selection(run_id):
    return {
        "outcome": "failed",
        "run_id": run_id,
        "failed_step": "validate_project_selection",
        "error_type": "LocalReleaseError",
        "error": "local-release-project-selection-invalid",
        "effects": [],
    }
