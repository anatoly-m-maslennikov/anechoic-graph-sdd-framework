"""Purge unused Anechoic images after production promotion."""

from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from tempfile import NamedTemporaryFile

from LAYER_2_RUNTIME_IMAGES_C81.LAYER_2_RUNTIME_IMAGES_C81__shared import (
    Cleanup,
    IMAGE,
    SCHEMA as SCHEMA,
    Runner,
    image_metadata as image_metadata,
    run_docker,
)
from LAYER_2_RUNTIME_IMAGES_C81.LAYER_2_RUNTIME_IMAGES_C81__shared import (
    INSTALLATION_LOCK_PATH,
)

from ..local_release_state import open_artifacts
from .release_cleanup_image_scan import purge_images


_OWNER_KEYS = (
    "org.anechoic.project",
    "org.anechoic.control_root",
    "org.anechoic.host_project_root",
)
_BROWSER_TEST_PREFIXES = ("anechoic-browser-", "anechoic-verified-browser-")
_LEGACY_TEST_TAG = re.compile(
    r"anechoic-runtime:\d+(?:\.\d+)+-(?:test|beta(?:-next)?)-"
    r"\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}Z-"
)
_BUILD_TAG = re.compile(r"anechoic-runtime:build-[0-9a-f]{32}")


def read_ready_images(path: Path, project_id: str) -> list[str]:
    if not path.exists():
        return []
    payload = json.loads(path.read_text(encoding="utf-8"))
    if (
        not isinstance(payload, dict)
        or payload.get("project_id") != project_id
        or not isinstance(payload.get("images"), list)
        or len(payload["images"]) > 3
        or any(
            not isinstance(item, str) or IMAGE.fullmatch(item) is None
            for item in payload["images"]
        )
    ):
        raise ValueError("Local release image history is invalid")
    return payload["images"]


def record_ready_images(
    path: Path, project_id: str, current: str, previous: str | None
) -> tuple[str, ...]:
    """Remember verified production images in deployment order."""
    history = read_ready_images(path, project_id)
    images = list(
        dict.fromkeys(
            image
            for image in (current, previous, *history)
            if image is not None
        )
    )[:2]
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as output:
        temporary = Path(output.name)
        json.dump({"project_id": project_id, "images": images}, output)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
    return tuple(images[1:])


def _has_owner(labels: dict[str, str], owner: dict[str, str]) -> bool:
    return all(
        key in owner and labels.get(key) == owner[key] for key in _OWNER_KEYS
    )


def _declares_owner(labels: dict[str, str]) -> bool:
    return any(key in labels for key in _OWNER_KEYS)


def _foreign_owner(labels: dict[str, str], owner: dict[str, str]) -> bool:
    project_id = labels.get("org.anechoic.project", "")
    root = labels.get("org.anechoic.host_project_root", "")
    control = labels.get("org.anechoic.control_root", "")
    return (
        bool(owner)
        and project_id != owner.get("org.anechoic.project")
        and re.fullmatch(r"[0-9a-f]{64}", project_id) is not None
        and Path(root).is_absolute()
        and ".." not in Path(root).parts
        and control.startswith((".anechoic_", "_anechoic_"))
        and len(control) > len(".anechoic_")
        and len(Path(control).parts) == 1
    )


def _test_tags(metadata) -> tuple[str, ...]:
    tags = tuple(metadata.RepoTags or ())
    candidates = {
        f"anechoic-runtime:{role}-{metadata.Id[7:]}"
        for role in ("test", "beta", "beta-next")
    }
    short_id = metadata.Id[7:19]
    if all(
        tag in candidates
        or _BUILD_TAG.fullmatch(tag)
        or tag.partition(":")[0].startswith(_BROWSER_TEST_PREFIXES)
        or (
            tag.endswith(short_id)
            and _LEGACY_TEST_TAG.fullmatch(tag[: -len(short_id)])
        )
        for tag in tags
    ):
        return tags
    return ()


@contextmanager
def _candidate_checkout_lock(root: Path, candidate_root: Path):
    if candidate_root == root:
        yield
        return
    lock = candidate_root / INSTALLATION_LOCK_PATH
    if lock.resolve() != lock:
        raise ValueError("Candidate checkout lock path is unsafe")
    try:
        descriptor = os.open(lock, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        yield
        return
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError("Candidate checkout lock is not a file")
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(descriptor)


def _container_references(
    root: Path, runner: Runner | None, image: str
) -> bool:
    return bool(
        run_docker(
            root,
            runner,
            "container",
            "ls",
            "--all",
            "--filter",
            f"ancestor={image}",
            "--quiet",
        ).strip()
    )


def _image_inventory(root, runner, *, runtime_only=False):
    scope = ("--filter", f"label={SCHEMA}=1") if runtime_only else ()
    images = set(
        run_docker(
            root,
            runner,
            "image",
            "ls",
            "--all",
            "--no-trunc",
            "--quiet",
            *scope,
        ).splitlines()
    )
    if any(IMAGE.fullmatch(image) is None for image in images):
        raise ValueError("Docker cleanup identifiers are invalid")
    return images


def _eligible_image(metadata, owner):
    labels = metadata.Config.Labels
    return (
        _has_owner(labels, owner)
        or _foreign_owner(labels, owner)
        or (not _declares_owner(labels) and bool(_test_tags(metadata)))
    )


def cleanup_obsolete_images(
    root: Path,
    current_image: str,
    fingerprint: str,
    cleanup: Cleanup,
    runner: Runner | None = None,
    *,
    previous_image: str | None = None,
    previous_images: tuple[str, ...] = (),
) -> None:
    previous = next(
        (
            image
            for image in (*previous_images, previous_image)
            if image is not None and image != current_image
        ),
        None,
    )
    try:
        observed = _image_inventory(root, runner, runtime_only=True)
        active_images = {
            image
            for _, image, _ in open_artifacts(root)
            if isinstance(image, str)
        }
    except OSError, RuntimeError, ValueError, subprocess.TimeoutExpired:
        cleanup.pending = True
        cleanup.notes.append(
            "Runtime image discovery unavailable; unproven images retained."
        )
        return
    protected = {current_image, previous} | active_images
    purge_images(
        root, runner, observed - protected, cleanup, sys.modules[__name__]
    )
