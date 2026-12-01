"""Purge obsolete Anechoic runtime images in the selected Docker context."""

from pathlib import Path


def _remove_image(root, runner, image, cleanup, gate, strict_project=False):
    metadata = gate.image_metadata(root, runner, image)
    if not (
        gate._production_image(metadata, cleanup.owner)
        if strict_project
        else gate._eligible_image(metadata, cleanup.owner)
    ):
        cleanup.pending = True
        cleanup.notes.append(f"Image {image} retained: ownership unproven.")
        return False
    labels = metadata.Config.Labels
    candidate_root = Path(labels.get("org.anechoic.host_project_root", root))
    with gate._candidate_checkout_lock(root, candidate_root):
        if any(
            candidate == image
            for _, candidate, _ in gate.open_artifacts(candidate_root)
        ):
            return False
        if gate._container_references(root, runner, image):
            cleanup.pending = True
            cleanup.notes.append(
                f"Image {image} retained: a container uses it."
            )
            return False
        observed = gate.image_metadata(root, runner, image)
        if observed != metadata:
            raise ValueError("Image tags or ownership changed")
        tags = tuple(observed.RepoTags or ())
        gate.run_docker(root, runner, "image", "rm", *(tags or (image,)))
    return True


def purge_images(
    root, runner, candidates, cleanup, gate, *, strict_project=False
):
    removed = set()
    for image in sorted(candidates):
        try:
            if _remove_image(
                root, runner, image, cleanup, gate, strict_project
            ):
                removed.add(image)
        except (
            OSError,
            RuntimeError,
            ValueError,
            gate.subprocess.TimeoutExpired,
        ):
            cleanup.pending = True
            cleanup.notes.append(
                f"Image {image} retained: inspection or removal unverified."
            )
    _verify_purged(root, runner, removed, cleanup, gate)


def _verify_purged(root, runner, removed, cleanup, gate):
    if not removed:
        return
    try:
        remaining = gate._image_inventory(root, runner)
        cleanup.notes.extend(
            f"Purged obsolete Anechoic image {image}."
            for image in sorted(removed - remaining)
        )
        cleanup.notes.extend(
            f"Image {image} still exists in Docker."
            for image in sorted(removed & remaining)
        )
        cleanup.pending |= bool(removed & remaining)
    except OSError, RuntimeError, ValueError, gate.subprocess.TimeoutExpired:
        cleanup.pending = True
        cleanup.notes.append("Docker image removal could not be verified.")
