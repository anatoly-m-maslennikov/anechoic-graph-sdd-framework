"""Prove ownership before replacing the prior Project MCP container."""

import json
import re
import subprocess

from LAYER_1_BUILD_IMAGE_C81.LAYER_1_BUILD_IMAGE_C81__shared import (
    archive_container_log,
)


def _remove_previous(
    root,
    identifier,
    row,
    candidate_image,
    cleanup,
    runner,
    cleanup_runner,
    image_labels,
    run_id,
):
    if identifier in cleanup.attempted:
        note = f"Prior container {identifier} retained after failed removal."
        return None, note, True
    prior_id = row.get("Image", "")
    if prior_id == candidate_image:
        return (
            identifier,
            "Retained the exact candidate Project MCP container "
            "for canonical reuse.",
            False,
        )
    image_labels(root, cleanup_runner, prior_id)
    cleanup.attempted.add(identifier)
    stopped = runner(("docker", "container", "stop", identifier), root)
    if getattr(stopped, "returncode", 1) != 0:
        return (
            None,
            "The proven prior Project MCP container was retained "
            "because stop failed.",
            True,
        )
    try:
        archive_container_log(
            root, run_id, identifier, prior_id, runner=cleanup_runner
        )
    except OSError, RuntimeError, ValueError, subprocess.SubprocessError:
        return (
            None,
            f"Prior container {identifier} retained after log export failed.",
            True,
        )
    removed = runner(("docker", "container", "rm", identifier), root)
    if getattr(removed, "returncode", 1) == 0:
        return (
            None,
            f"Stopped and removed prior Project MCP container {identifier} "
            "with exact Project labels.",
            False,
        )
    return (
        None,
        "A proven prior Project MCP container was retained "
        "because removal failed.",
        True,
    )


def _owns_port(row, root, selection, prior_project, port):
    labels = (
        row.get("Config", {}).get("Labels") if isinstance(row, dict) else None
    )
    return (
        isinstance(labels, dict)
        and labels.get("org.anechoic.project") == prior_project
        and labels.get("org.anechoic.service") == "mcp-http"
        and labels.get("org.anechoic.control_root")
        == selection.control_relative.as_posix()
        and labels.get("org.anechoic.host_project_root") == str(root)
        and isinstance(row.get("State"), dict)
        and row["State"].get("Running") is True
        and (row.get("Ports") or {}).get("8092/tcp")
        == [{"HostIp": "127.0.0.1", "HostPort": str(port)}]
    )


def _inspect_previous_row(root, identifier, runner):
    inspected = runner(
        (
            "docker",
            "container",
            "inspect",
            "--format",
            (
                '{"Image":{{json .Image}},"State":{'
                '"Running":{{json .State.Running}}},'
                '"Config":{"Labels":{{json .Config.Labels}}},'
                '"Ports":{{json .NetworkSettings.Ports}}}'
            ),
            identifier,
        ),
        root,
    )
    if inspected.returncode != 0:
        raise ValueError("Prior container inspection failed.")
    return json.loads(inspected.stdout)


def _port_owners(root, selection, prior_project, port, runner):
    result = runner(
        (
            "docker",
            "ps",
            "--no-trunc",
            "--filter",
            f"label=org.anechoic.project={prior_project}",
            "--format",
            "{{.ID}}",
        ),
        root,
    )
    if result.returncode != 0:
        raise ValueError("Prior container discovery failed.")
    matches = []
    for identifier in result.stdout.splitlines():
        if re.fullmatch(r"[0-9a-f]{64}", identifier) is None:
            raise ValueError("Prior container identity is invalid.")
        row = _inspect_previous_row(root, identifier, runner)
        if _owns_port(row, root, selection, prior_project, port):
            matches.append((identifier, row))
    return matches


def previous_container(
    root,
    selection,
    prior_project,
    port,
    candidate_image,
    cleanup,
    runner,
    cleanup_runner,
    image_labels,
    default_note,
    *,
    run_id,
):
    if prior_project is None:
        return None, default_note, False
    try:
        matches = _port_owners(root, selection, prior_project, port, runner)
    except AttributeError, OSError, TypeError, ValueError:
        return (
            None,
            "Prior containers were retained because discovery or inspection "
            "failed.",
            True,
        )
    if len(matches) > 1:
        return (
            None,
            "Prior Project MCP containers were retained because production "
            "port ownership was ambiguous.",
            True,
        )
    if not matches:
        return None, default_note, False
    identifier, row = matches[0]
    return _remove_previous(
        root,
        identifier,
        row,
        candidate_image,
        cleanup,
        runner,
        cleanup_runner,
        image_labels,
        run_id,
    )
