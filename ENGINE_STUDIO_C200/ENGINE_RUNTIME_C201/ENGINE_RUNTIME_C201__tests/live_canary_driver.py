"""Run the authorized Stage 1 live Project canary against one exact candidate.

This private operator driver is deliberately not a release or cutover command.
It starts only the immutable IID already bound to passing build and smoke
receipts, on an explicit non-production loopback port.  It never retries a
write, replays a run, stops production, or deletes through a public tool.
"""

import argparse
import json
import re
import subprocess
from functools import partial
from ipaddress import IPv4Address
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from uuid import uuid4

from .live_canary_cleanup import CanaryFiles, ConfirmedQueryFileCleanup, Evidence
from .live_canary_receipts import verify_receipts
from .local_mcp_atom_effects import check_atom_effects
from .orbstack_mcp_smoke import check_session, rpc_result
from .stage1_effect_cases import Stage1EffectCases

_IMAGE_ID = re.compile(r"sha256:[0-9a-f]{64}")
_CONTAINER_ID = re.compile(r"[a-z0-9][a-z0-9_.-]{0,127}")


class CanaryDriverError(RuntimeError):
    """The live canary was not authorized to write, or did not settle."""


def _canonical_directory(value, label):
    path = Path(value)
    try:
        path = path.resolve(strict=True)
    except OSError as error:
        raise CanaryDriverError(
            f"{label} is not an existing directory: {path}"
        ) from error
    if not path.is_dir() or not path.is_absolute():
        raise CanaryDriverError(f"{label} is not a canonical directory: {path}")
    return path


def _contained(child, parent, label):
    try:
        child.relative_to(parent)
    except ValueError as error:
        raise CanaryDriverError(f"{label} is outside its declared parent") from error
    return child


def _port(value, label):
    try:
        port = int(value)
    except (TypeError, ValueError) as error:
        raise CanaryDriverError(f"{label} is not an integer TCP port") from error
    if not 1 <= port <= 65535:
        raise CanaryDriverError(f"{label} must be between 1 and 65535")
    return port


def _exact_iid(value):
    if not _IMAGE_ID.fullmatch(value):
        raise CanaryDriverError("Verified candidate is not a full immutable IID")
    return value


def _docker(*arguments, capture=False):
    command = ("docker", "--context", "orbstack", *arguments)
    if capture:
        return subprocess.check_output(command, text=True).strip()
    subprocess.run(command, check=True)


def _inspect_candidate(image_id):
    observed = _docker(
        "image",
        "inspect",
        image_id,
        "--format",
        '{{.Id}} {{.Os}}/{{.Architecture}} {{index .Config.Labels "org.anechoic.runtime.stack"}}',
        capture=True,
    )
    if observed != f"{image_id} linux/arm64 studio":
        raise CanaryDriverError(
            "Candidate image identity, platform, or Studio label differs from verified IID"
        )


def _launch_command(container, image_id, project, settings, state, port):
    return (
        "run",
        "-d",
        "--name",
        container,
        "-p",
        f"127.0.0.1:{port}:8000",
        "--mount",
        f"type=bind,source={project},target=/project",
        "--mount",
        f"type=bind,source={settings},target=/etc/anechoic/settings.toml,readonly",
        "--mount",
        f"type=bind,source={state},target=/var/lib/anechoic",
        image_id,
        "--settings",
        "/etc/anechoic/settings.toml",
        "--listen",
        # C207 must accept the Docker port-forward inside this isolated
        # container; only the explicit host mapping above is externally bound.
        str(IPv4Address(0)),
    )


def _session(state, child, timeout=120):
    path = state / "session.json"
    deadline = monotonic() + timeout
    while monotonic() < deadline:
        if path.is_file():
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as error:
                raise CanaryDriverError(
                    "Candidate wrote malformed session evidence"
                ) from error
            if not isinstance(payload, dict):
                raise CanaryDriverError("Candidate session evidence is not an object")
            return payload
        if (
            _docker("inspect", "--format", "{{.State.Running}}", child, capture=True)
            != "true"
        ):
            raise CanaryDriverError("Candidate exited before full Project readiness")
        sleep(0.1)
    raise CanaryDriverError("Candidate did not publish full Project readiness")


def _selected_binding(session):
    projects = session.get("projects") if isinstance(session, dict) else None
    if not isinstance(projects, list) or len(projects) != 1:
        raise CanaryDriverError("Candidate did not stage exactly the selected Project")
    binding = projects[0]
    if (
        not isinstance(binding, dict)
        or binding.get("root") != "/project"
        or not isinstance(binding.get("instance"), str)
        or not binding["instance"]
        or not isinstance(binding.get("token"), str)
        or not binding["token"]
        or not isinstance(binding.get("model_basis"), str)
        or not binding["model_basis"]
        or not isinstance(binding.get("staging_commit"), str)
        or not binding["staging_commit"]
        or not isinstance(binding.get("projection_commit"), str)
        or not binding["projection_commit"]
    ):
        raise CanaryDriverError(
            "Candidate session lacks complete selected Project readiness"
        )
    return binding


def _teardown_candidate(container, *, required):
    """Stop and remove only this canary; never hide acceptance teardown loss."""
    errors = []
    try:
        running = _docker(
            "inspect", "--format", "{{.State.Running}}", container, capture=True
        )
        if running != "true":
            raise CanaryDriverError("Canary container stopped before required teardown")
        _docker("stop", "--time", "20", container)
    except (CanaryDriverError, OSError, subprocess.SubprocessError) as error:
        errors.append(error)
    try:
        _docker("rm", container)
    except (OSError, subprocess.SubprocessError) as error:
        errors.append(error)
    if errors and required:
        raise CanaryDriverError("Canary container teardown did not settle") from errors[
            0
        ]


def _verify_admitted_component(
    request, binding, project, component, component_id, files
):
    """Bind one explicit component directory to its published C214 placement."""
    # check_project_query already binds this MCP session to binding.model_basis.
    # Check only the admitted C214 Component against the published Model.
    # Listing the entire Structure could spill a query result during preflight.
    if not re.fullmatch(r"C[0-9]+", component_id):
        raise CanaryDriverError("Expected an explicit Component ID")
    sql = (
        "SELECT c.id, json_extract_string(c.identity, '$.source') "
        "FROM canon.mrt_components c "
        "JOIN canon.mrt_project p ON c.basis = p.basis "
        "JOIN canon.mrt_model m ON p.model_basis = m.basis "
        f"WHERE c.id = '{component_id}'"
    )
    result = rpc_result(
        request(
            "tools/call",
            number=6,
            params={
                "name": "query_run",
                "arguments": {"sql": sql, "result_format": "json_matrix"},
            },
        ),
        "published C214 Component placement",
    )
    payload = result.get("structuredContent")
    if (
        result.get("isError", False)
        or not isinstance(payload, dict)
        or payload.get("has_more") is not False
        or payload.get("column_count") != 2
        or not isinstance(payload.get("rows"), list)
    ):
        raise CanaryDriverError("Published C214 Component placement did not settle")
    rows = [
        row
        for row in payload["rows"]
        if isinstance(row, list) and len(row) == 2 and row[0] == component_id
    ]
    if len(rows) != 1 or not isinstance(rows[0][1], str):
        raise CanaryDriverError("Selected Component is not exactly published by C214")
    try:
        published = Path(rows[0][1]).relative_to("/project")
    except ValueError as error:
        raise CanaryDriverError(
            "Published C214 Component source is outside the selected Project mount"
        ) from error
    expected = component.relative_to(project)
    if published.parent != expected or not (project / published).is_file():
        raise CanaryDriverError(
            "Explicit Component directory differs from published C214 placement"
        )
    destinations = {
        files.expected_path("AN-S-1", 1, "draft").parent.relative_to(project),
        files.expected_path("AN-S-1", 1, "ready").parent.relative_to(project),
        files.expected_path("AN-S-1", 2, "draft").parent.relative_to(project),
    }
    if destinations != {expected / "01_draft", expected / "02_ready"}:
        raise CanaryDriverError(
            "Canary carrier destinations differ from C214 Component placement"
        )
    files.evidence.record(
        "component_placement_verified",
        component_id=component_id,
        component_source=str(published),
        carrier_directories=sorted(str(path) for path in destinations),
    )


def _check_admitted_effects(
    request, binding, project, component, component_id, files, cases
):
    _verify_admitted_component(
        request, binding, project, component, component_id, files
    )
    return check_atom_effects(
        project,
        request,
        component=component_id,
        live_files=files,
        stage1_cases=cases,
    )


def _validate_scope(project, control, component):
    project = _canonical_directory(project, "live Project")
    control = _contained(
        _canonical_directory(control, "declared Project control directory"),
        project,
        "declared Project control directory",
    )
    component = _contained(
        _canonical_directory(component, "admitted Component directory"),
        control,
        "admitted Component directory",
    )
    if component == control:
        raise CanaryDriverError(
            "Admitted Component directory must not be the control directory"
        )
    return project, control, component


def run(
    build_evidence,
    smoke_evidence,
    source_root,
    project,
    control,
    component_id,
    component_directory,
    candidate_port,
    production_port,
):
    """Perform one canary attempt; any error leaves uncertain writes untouched."""
    receipts = verify_receipts(build_evidence, smoke_evidence, source_root)
    image_id = _exact_iid(receipts.image_id)
    project, control, component_directory = _validate_scope(
        project, control, component_directory
    )
    if not re.fullmatch(r"C[0-9]+", component_id):
        raise CanaryDriverError("Admitted Component must be an explicit Component ID")
    candidate_port = _port(candidate_port, "candidate port")
    production_port = _port(production_port, "production port")
    if candidate_port == production_port:
        raise CanaryDriverError(
            "Candidate port must differ from the explicit production port"
        )
    cases = Stage1EffectCases.load(Path(build_evidence) / "stage1-effect-cases.json")
    if cases.plan_sha256 != receipts.stage1_cases_sha256:
        raise CanaryDriverError(
            "Generated effect plan changed after receipt verification"
        )

    container = f"studio-live-canary-{uuid4().hex}"
    if not _CONTAINER_ID.fullmatch(container):  # Defensive future-proofing.
        raise AssertionError("Generated invalid Docker container identifier")
    _inspect_candidate(image_id)
    with TemporaryDirectory(prefix="studio-live-canary-") as scratch:
        scratch = Path(scratch).resolve(strict=True)
        settings, state = scratch / "settings.toml", scratch / "state"
        state.mkdir(mode=0o700)
        # /project is the complete selected Project mount, not a reduced
        # fixture. container_start/project_runtime_supervision performs the actual
        # inventory, admission, foreground publication, and readiness checks.
        settings.write_text('enabled_projects = ["/project"]\n', encoding="utf-8")
        teardown_attempted = False
        try:
            child = _docker(
                *_launch_command(
                    container, image_id, project, settings, state, candidate_port
                ),
                capture=True,
            )
            if not child:
                raise CanaryDriverError("Docker did not return a canary container ID")
            binding = _selected_binding(_session(state, child))
            with Evidence(
                Path(source_root).resolve(strict=True), uuid4().hex
            ) as evidence:
                files = CanaryFiles(project, control, component_directory, evidence)
                csv_cleanup = ConfirmedQueryFileCleanup(project, evidence)
                check_session(
                    binding,
                    f"http://127.0.0.1:{candidate_port}",
                    require_tools=True,
                    check_local_effects=partial(
                        _check_admitted_effects,
                        binding=binding,
                        project=project,
                        component=component_directory,
                        component_id=component_id,
                        files=files,
                        cases=cases,
                    ),
                    stage1_cases=cases,
                    project_host_path=project,
                    csv_cleanup_file=csv_cleanup.cleanup,
                )
                # check_atom_effects calls CanaryFiles.finish, which verifies
                # query-published absence before this success is returned.
                cases.complete()
                teardown_attempted = True
                _teardown_candidate(container, required=True)
                evidence.record(
                    "canary_complete",
                    source_revision=receipts.source_revision,
                    image_id=image_id,
                    stage1_cases_sha256=cases.plan_sha256,
                )
        finally:
            # Dispose once on earlier failures; never repeat strict teardown.
            if not teardown_attempted:
                _teardown_candidate(container, required=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build_evidence", type=Path)
    parser.add_argument("smoke_evidence", type=Path)
    parser.add_argument("source_root", type=Path)
    parser.add_argument(
        "project", type=Path, help="Explicit canonical live Project root"
    )
    parser.add_argument(
        "control", type=Path, help="Explicit declared Project control directory"
    )
    parser.add_argument("component_id", help="Explicit admitted Component ID")
    parser.add_argument(
        "component_directory",
        type=Path,
        help="Explicit existing admitted Component directory",
    )
    parser.add_argument(
        "candidate_port", help="Explicit non-production loopback host port"
    )
    parser.add_argument(
        "production_port", help="Explicit production host port; never used"
    )
    args = parser.parse_args()
    try:
        run(**vars(args))
    except (
        CanaryDriverError,
        OSError,
        RuntimeError,
        subprocess.SubprocessError,
    ) as error:
        parser.exit(1, f"LIVE CANARY BLOCKED: {error}\n")


if __name__ == "__main__":
    main()
