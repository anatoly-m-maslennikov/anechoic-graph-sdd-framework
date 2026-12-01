"""Retire inspected obsolete resources belonging to the selected Project."""

from pathlib import Path
import re
import subprocess

from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (
    IMAGE,
    IDENTIFIER,
    Container,
    Cleanup,
    Runner,
    archive_container_log,
    image_labels,
    image_metadata,
    owner_labels,
    run_docker,
)
from .release_cleanup_images import (
    cleanup_obsolete_images as cleanup_obsolete_images,
    _production_image,
)


def _identifiers(output: str, pattern: re.Pattern[str]) -> set[str]:
    identifiers = set(output.splitlines())
    if any(pattern.fullmatch(value) is None for value in identifiers):
        raise ValueError("Docker cleanup identifiers are invalid")
    return identifiers


def _owned(row: Container, root: Path, project_id: str, control: str) -> bool:
    labels = row.Config.Labels
    return all(
        labels.get(key) == value
        for key, value in {
            "org.anechoic.project": project_id,
            "org.anechoic.service": "mcp-http",
            "org.anechoic.control_root": control,
            "org.anechoic.host_project_root": str(root),
        }.items()
    )


def _inspect_container(root, runner, identifier):
    projection = (
        '{"Image":{{json .Image}},"State":{"Running":{{json .State.Running}},'
        '"Status":{{json .State.Status}},"ExitCode":{{json .State.ExitCode}}},'
        '"Config":{"Labels":{{json .Config.Labels}}}}'
    )
    return Container.model_validate_json(
        run_docker(
            root,
            runner,
            "container",
            "inspect",
            "--format",
            projection,
            identifier,
        )
    )


def _remove_container(
    root: Path,
    runner: Runner | None,
    identifier: str,
    project_id: str,
    control: str,
    current_image: str,
    fingerprint: str,
    cleanup: Cleanup,
    run_id: str,
    eligible_images: set[str] | None,
) -> None:
    row = _inspect_container(root, runner, identifier)
    if not _owned(row, root, project_id, control):
        cleanup.notes.append(
            f"Container {identifier} retained: Project ownership unproven."
        )
        cleanup.pending = True
        return
    if (
        row.Image == current_image
        or (eligible_images is not None and row.Image not in eligible_images)
        or row.State.Running
        or row.State.Status not in {"exited", "dead"}
    ):
        cleanup.notes.append(
            f"Container {identifier} retained: current, running or not proven stopped."
        )
        return
    if IMAGE.fullmatch(row.Image) is None:
        raise ValueError("Container image identity is invalid")
    image_labels(root, runner, row.Image)
    if eligible_images is not None and not _production_image(
        image_metadata(root, runner, row.Image), cleanup.owner
    ):
        raise ValueError("Production image identity changed")
    archive_container_log(
        root, run_id, identifier, row.Image, row.State.ExitCode, runner=runner
    )
    cleanup.images.add(row.Image)
    cleanup.attempted.add(identifier)
    run_docker(root, runner, "container", "rm", identifier)
    cleanup.notes.append(
        f"Removed obsolete stopped Project container {identifier}."
    )


def _discover_containers(root, project_id, runner):
    return _identifiers(
        run_docker(
            root,
            runner,
            "container",
            "ls",
            "--all",
            "--no-trunc",
            "--filter",
            f"label=org.anechoic.project={project_id}",
            "--quiet",
        ),
        IDENTIFIER,
    )


def cleanup_stopped_containers(
    root: Path,
    project_id: str,
    control: str,
    current_image: str,
    fingerprint: str,
    runner: Runner | None = None,
    *,
    cleanup: Cleanup | None = None,
    run_id: str = "cleanup",
    eligible_images: set[str] | None = None,
) -> Cleanup:
    if cleanup is None:
        cleanup = Cleanup(owner=owner_labels(root, project_id, control))
    try:
        identifiers = _discover_containers(root, project_id, runner)
    except OSError, RuntimeError, ValueError, subprocess.TimeoutExpired:
        cleanup.pending = True
        cleanup.notes.append(
            "Stopped-container discovery unavailable; resources retained."
        )
        return cleanup
    for identifier in sorted(identifiers):
        if identifier in cleanup.attempted:
            continue
        try:
            _remove_container(
                root,
                runner,
                identifier,
                project_id,
                control,
                current_image,
                fingerprint,
                cleanup,
                run_id,
                eligible_images,
            )
        except OSError, RuntimeError, ValueError, subprocess.TimeoutExpired:
            cleanup.pending = True
            cleanup.notes.append(
                f"Container {identifier} retained: "
                "inspection, log export, or removal failed."
            )
    return cleanup


from .release_cleanup_pregate import retire_before_gates as retire_before_gates
