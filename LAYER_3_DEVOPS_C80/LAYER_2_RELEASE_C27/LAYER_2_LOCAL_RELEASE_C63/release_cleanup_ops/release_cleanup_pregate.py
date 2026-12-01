"""Retire proven obsolete Project production resources before gates."""

from pathlib import Path
import subprocess
import sys

from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (
    IDENTIFIER,
    LocalReleaseError,
    owner_labels,
    read_ready_images,
    inspect_running_release_container,
)
from ..local_release_state import pregate_journal_images
from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (
    _project_path,
)
from . import release_cleanup_images as images
from .release_cleanup_image_scan import purge_images


def retire_before_gates(root, selection, current, prior, run_id, runner):
    """Fail closed unless Ready history and current runtime can be proved."""
    from . import release_cleanup as containers

    try:
        history_path = _project_path(
            root,
            Path(".anechoic_runtime/simple_local_release/ready-images.json"),
            label="simple-image-history",
        )
        history = read_ready_images(history_path, selection.instance_id)
        if (
            len(history) < 2
            or history[0] != current
            or current != prior
            or history[0] == history[1]
        ):
            raise ValueError("current and previous Ready images unavailable")
        control = selection.control_relative.as_posix()
        owner = owner_labels(root, selection.instance_id, control)
        journal_images, evidence = pregate_journal_images(
            root, selection, history
        )
        protected = {current, history[1]} | journal_images
        container = evidence.get("container_id")
        port = evidence.get("port")
        fingerprint = evidence.get("fingerprint")
        if (
            not isinstance(container, str)
            or IDENTIFIER.fullmatch(container) is None
            or type(port) is not int
            or not 1 <= port <= 65535
            or not isinstance(fingerprint, str)
            or len(fingerprint) != 64
            or any(c not in "0123456789abcdef" for c in fingerprint)
            or evidence.get("endpoint")
            != f"http://127.0.0.1:{port}/anechoic/mcp"
        ):
            raise ValueError("current production identity unavailable")
        if not inspect_running_release_container(
            root, selection, current, fingerprint, port, container, runner
        ):
            raise ValueError("current running Project image unavailable")
        observed = images._image_inventory(root, runner, runtime_only=True)
        eligible = set()
        retained = set()
        for image in observed - protected:
            metadata = images.image_metadata(root, runner, image)
            if images._production_image(metadata, owner):
                eligible.add(image)
            else:
                retained.add(image)
        cleanup = containers.cleanup_stopped_containers(
            root,
            selection.instance_id,
            control,
            current,
            "",
            runner,
            run_id=run_id,
            eligible_images=eligible,
        )
        purge_images(
            root, runner, eligible, cleanup, images, strict_project=True
        )
        if retained:
            cleanup.notes.append(
                f"Retained {len(retained)} images with unproven Project production identity."
            )
        for note in cleanup.notes:
            print(f"Pre-gate retention: {note}", file=sys.stderr)
    except (
        OSError,
        RuntimeError,
        ValueError,
        TypeError,
        AttributeError,
        KeyError,
        LocalReleaseError,
        subprocess.TimeoutExpired,
    ) as error:
        print(
            f"Pre-gate retention incomplete; unproven resources retained: {error}",
            file=sys.stderr,
        )
