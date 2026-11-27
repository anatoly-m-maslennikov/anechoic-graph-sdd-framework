"""Purge unused test images and retain the Project's production history."""

import json
import os
from pathlib import Path
import subprocess
from tempfile import NamedTemporaryFile

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    Cleanup,
    IMAGE,
    SCHEMA,
    Runner,
    image_labels,
    image_metadata,
    run_docker,
)

from .local_release_state import open_artifacts
from .release_test_images import (
    _container_references,
    _declares_owner,
    _foreign_owner,
    _has_owner,
    _image_inventory,
    _purge_test_images,
    _test_tags,
)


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
    )[:3]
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


def _remove_image(
    root: Path,
    runner: Runner | None,
    image: str,
    current_image: str,
    cleanup: Cleanup,
) -> None:
    if image == current_image:
        cleanup.notes.append(f"Image {image} retained: exact candidate image.")
        return
    labels = image_labels(root, runner, image)
    if not _has_owner(labels, cleanup.owner):
        if _declares_owner(labels):
            cleanup.pending |= not _foreign_owner(labels, cleanup.owner)
            cleanup.notes.append(
                f"Image {image} retained: foreign or incomplete declared "
                "ownership."
            )
        else:
            cleanup.pending = True
            cleanup.notes.append(
                f"Image {image} retained without Project ownership evidence."
            )
        return
    if _container_references(root, runner, image):
        cleanup.notes.append(
            f"Image {image} retained: a container still uses it."
        )
        cleanup.pending = True
        return
    run_docker(root, runner, "image", "rm", image)
    cleanup.notes.append(f"Removed obsolete Project-owned image {image}.")


def _labeled_images(root, runner):
    observed = list(
        dict.fromkeys(
            run_docker(
                root,
                runner,
                "image",
                "ls",
                "--no-trunc",
                "--quiet",
                "--filter",
                f"label={SCHEMA}=1",
            ).splitlines()
        )
    )
    if any(IMAGE.fullmatch(image) is None for image in observed):
        raise ValueError("Docker cleanup identifiers are invalid")
    return observed


def _discover_images(
    root: Path, runner: Runner | None, current_image: str, cleanup: Cleanup
) -> tuple[list[str], dict[str, dict[str, str]]]:
    observed = _labeled_images(root, runner)
    owned, candidates = [], {}
    for image in observed:
        if image == current_image:
            continue
        try:
            metadata = image_metadata(root, runner, image)
            labels = metadata.Config.Labels
            if _test_tags(metadata) and (
                _has_owner(labels, cleanup.owner)
                or _foreign_owner(labels, cleanup.owner)
            ):
                candidates[image] = labels
                continue
            if _has_owner(labels, cleanup.owner):
                cleanup.images.add(image)
                owned.append(image)
            elif _declares_owner(labels):
                cleanup.pending |= not _foreign_owner(labels, cleanup.owner)
                cleanup.notes.append(
                    f"Image {image} retained: foreign or incomplete declared "
                    "ownership."
                )
            else:
                cleanup.pending = True
                cleanup.notes.append(
                    f"Image {image} retained without Project ownership "
                    "evidence."
                )
        except OSError, RuntimeError, ValueError, subprocess.TimeoutExpired:
            cleanup.pending = True
            cleanup.notes.append(
                f"Image {image} retained: ownership inspection failed."
            )
    return owned, candidates


def _retain_previous_images(
    root, runner, history, present, protected, cleanup
):
    retained = 0
    for image in history:
        if image is None or image in protected:
            continue
        protected.add(image)
        if IMAGE.fullmatch(image) and image not in present:
            cleanup.notes.append(
                f"Previous image {image} is absent from the selected Docker "
                "context."
            )
            continue
        try:
            if not _has_owner(
                image_labels(root, runner, image), cleanup.owner
            ):
                raise ValueError("Previous image ownership unproven")
            retained += 1
            cleanup.notes.append(
                f"Image {image} retained: verified Project ownership."
            )
        except OSError, RuntimeError, ValueError, subprocess.TimeoutExpired:
            cleanup.pending = True
            cleanup.notes.append(
                f"Image {image} retained: previous image ownership unproven."
            )
        if retained == 2:
            break
    return retained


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
    history = (*previous_images, previous_image)
    try:
        owned, candidates = _discover_images(
            root, runner, current_image, cleanup
        )
        present = _image_inventory(root, runner) if any(history) else set()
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
    protected = {current_image}
    retained = _retain_previous_images(
        root, runner, history, present, protected, cleanup
    )
    for image in owned:
        if retained == 2:
            break
        if image not in protected:
            protected.add(image)
            retained += 1
    _purge_test_images(root, runner, candidates, protected, cleanup)
    exclusions = protected | candidates.keys() | active_images
    _remove_unprotected_images(
        root, runner, current_image, cleanup, exclusions
    )


def _remove_unprotected_images(root, runner, current_image, cleanup, excluded):
    for image in sorted(cleanup.images - excluded):
        try:
            _remove_image(root, runner, image, current_image, cleanup)
        except OSError, RuntimeError, ValueError, subprocess.TimeoutExpired:
            cleanup.pending = True
            cleanup.notes.append(
                f"Image {image} retained: inspection or removal failed."
            )
