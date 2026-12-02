"""Admit and retire test images only after verifying their ownership."""

from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import re
import stat
import subprocess

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    IMAGE,
    INSTALLATION_LOCK_PATH,
    Runner,
    image_metadata,
    run_docker,
)

from .local_release_state import open_artifacts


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


def _image_inventory(root, runner):
    images = set(
        run_docker(
            root, runner, "image", "ls", "--all", "--no-trunc", "--quiet"
        ).splitlines()
    )
    if any(IMAGE.fullmatch(image) is None for image in images):
        raise ValueError("Docker cleanup identifiers are invalid")
    return images


def _purge_test_images(root, runner, candidates, protected, cleanup):
    removed = set()
    for image in sorted(candidates.keys() - protected):
        owner = candidates[image]
        try:
            candidate_root = Path(owner["org.anechoic.host_project_root"])
            with _candidate_checkout_lock(root, candidate_root):
                if any(
                    candidate == image
                    for _, candidate, _ in open_artifacts(candidate_root)
                ):
                    continue
                metadata = image_metadata(root, runner, image)
                tags = _test_tags(metadata)
                if not tags or not _has_owner(metadata.Config.Labels, owner):
                    raise ValueError("Test image role or ownership changed")
                if _container_references(root, runner, image):
                    cleanup.notes.append(
                        f"Test image {image} retained: a container still uses "
                        "it."
                    )
                    cleanup.pending = True
                    continue
                run_docker(root, runner, "image", "rm", *tags)
                removed.add(image)
        except OSError, RuntimeError, ValueError, subprocess.TimeoutExpired:
            cleanup.pending = True
            cleanup.notes.append(
                f"Test image {image} retained: checkout busy or removal "
                "unverified."
            )
    if removed:
        _verify_test_image_removals(root, runner, removed, cleanup)


def _verify_test_image_removals(root, runner, removed, cleanup):
    try:
        remaining = _image_inventory(root, runner)
        cleanup.notes.extend(
            f"Purged test image {image}."
            for image in sorted(removed - remaining)
        )
        cleanup.notes.extend(
            f"Test image {image} still exists in Docker."
            for image in sorted(removed & remaining)
        )
        cleanup.pending |= bool(removed & remaining)
    except OSError, RuntimeError, ValueError, subprocess.TimeoutExpired:
        cleanup.pending = True
        cleanup.notes.append(
            "Docker test image removal could not be verified."
        )
