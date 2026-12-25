"""Stage and verify guarded native Model sources for image admission."""

import json
import os
import re
import selectors
import shutil
from pathlib import Path
import subprocess
import sys
import time
from tempfile import TemporaryDirectory

from .image_model_stage_io import _read_output, _stage_sources

from .....FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared import (
    CEILINGS,
    ReadContext,
)
from .....FEATURE_TOOLS.ADAPTERS_C30.model.model_ontology_path__pub import (
    find_ontology_component,
)
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

ROOT = Path(__file__).resolve().parents[6]
ENGINE = "LAYER_4_ENGINE_STUDIO_C14"
PREVIOUS_ENGINE = "LAYER_3_ENGINE_STUDIO_C14"
ENGINE_ROOT = ROOT / ENGINE
PROGRAMMATIC = ENGINE_ROOT / "FEATURE_PROGRAMMATIC"
ONTOLOGY = "LAYER_1_META_ONTOLOGY_C9"
COMPILE = (
    "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51."
    "FEATURE_FORMAL_MODEL_GENERATOR.manifest_compiler_CS1.image_model_compile"
)


MAX_OUTPUT = 4 * 1024 * 1024
_DOCKER_ENVIRONMENT = frozenset(
    {
        "HOME",
        "PATH",
        "DOCKER_HOST",
        "DOCKER_CONTEXT",
        "DOCKER_CONFIG",
        "XDG_RUNTIME_DIR",
        "TMPDIR",
        "HTTP_PROXY",
        "HTTPS_PROXY",
        "ALL_PROXY",
        "NO_PROXY",
        "http_proxy",
        "https_proxy",
        "all_proxy",
        "no_proxy",
    }
)


def docker_client_environment(*, buildx_config=None):
    environment = {
        name: value
        for name, value in os.environ.items()
        if name in _DOCKER_ENVIRONMENT
    }
    if buildx_config is not None:
        environment["BUILDX_CONFIG"] = str(buildx_config)
    return environment


def bounded_run(
    argv,
    *,
    cwd,
    timeout,
    capture_stdout=True,
    max_output=MAX_OUTPUT,
    buildx_config=None,
    report_stderr=False,
):
    """Read a finite stdout prefix without retaining stderr or build logs."""
    deadline = None if timeout is None else time.monotonic() + timeout

    def remaining():
        if deadline is None:
            return None
        remaining_seconds = deadline - time.monotonic()
        if remaining_seconds <= 0:
            raise subprocess.TimeoutExpired(argv, timeout)
        return remaining_seconds

    environment = docker_client_environment(buildx_config=buildx_config)
    process = subprocess.Popen(
        argv,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE if capture_stdout else subprocess.DEVNULL,
        stderr=None if report_stderr else subprocess.DEVNULL,
        shell=False,
        env=environment,
    )
    selector = None
    output = bytearray()
    try:
        if capture_stdout:
            selector = selectors.DefaultSelector()
            selector.register(process.stdout, selectors.EVENT_READ)
            _read_output(selector, output, max_output, remaining)
        returncode = process.wait(timeout=remaining())
        return subprocess.CompletedProcess(
            argv, returncode, output.decode("utf-8"), ""
        )
    finally:
        _close_process(selector, process)


def inspect_previous_image(image: str, *, timeout: float | None) -> dict:
    if re.fullmatch(r"sha256:[0-9a-f]{64}", image) is None:
        raise ValueError("Previous image must be an immutable image ID")
    result = bounded_run(
        ["docker", "image", "inspect", image], cwd=ROOT, timeout=timeout
    )
    if result.returncode:
        raise ValueError("Previous ready image is unavailable")
    [details] = json.loads(result.stdout)
    if (
        details.get("Id") != image
        or details.get("Os") != "linux"
        or (details["Config"]["Labels"] or {}).get(
            "org.anechoic.runtime.schema"
        )
        != "1"
    ):
        raise ValueError(
            "Previous ready image is not an admitted runtime image"
        )
    return details


def previous_claims(component: Path, image: str, *, timeout: float | None):
    deadline = None if timeout is None else time.monotonic() + timeout
    details = inspect_previous_image(image, timeout=_remaining(deadline))

    selector = component.parent / "selector.py"
    beta_selector = component.parent / "beta_selector.py"
    if any(
        set(str(path)) & {",", "\n", "\r"}
        for path in (component, selector, beta_selector)
    ):
        raise ValueError("Native selector mount path is invalid")
    shutil.copyfile(
        ENGINE_ROOT
        / "FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/offline_workbench/native_model_selector.py",
        selector,
    )
    shutil.copyfile(
        ENGINE_ROOT
        / "FEATURE_PROGRAMMATIC/KERNEL_MIXER_beta_C67/model_claim_selection__pub.py",
        beta_selector,
    )
    codec_mounts = _codec_mounts(component, details)
    result = bounded_run(
        [
            "docker",
            "run",
            "--rm",
            "--pull=never",
            "--network=none",
            "--read-only",
            "--mount",
            f"type=bind,src={component},dst=/model,readonly",
            "--mount",
            f"type=bind,src={selector},dst=/selector.py,readonly",
            "--mount",
            f"type=bind,src={beta_selector},dst=/beta_selector.py,readonly",
            *codec_mounts,
            "--entrypoint",
            "/opt/venv/bin/python",
            image,
            "-B",
            "/selector.py",
            "/model",
        ],
        cwd=ROOT,
        timeout=_remaining(deadline),
        report_stderr=True,
    )
    if result.returncode:
        raise ValueError(
            "Previous ready image could not select native Model Claims"
        )
    return json.loads(result.stdout)


def _remaining(deadline: float | None) -> float | None:
    if deadline is None:
        return None
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise subprocess.TimeoutExpired("native model refresh", 0)
    return remaining


def _run(command: list[str], deadline: float | None) -> str:
    result = subprocess.run(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        text=True,
        timeout=_remaining(deadline),
        check=True,
    )
    return result.stdout.strip()


def stage_model(
    project: Path, control: Path, timeout: float | None, previous: str | None
) -> str:
    deadline = None if timeout is None else time.monotonic() + timeout
    source = find_ontology_component(control)
    compile_command = [sys.executable, "-B", "-P", "-m", COMPILE]
    if source is None:
        if previous is not None:
            inspect_previous_image(previous, timeout=_remaining(deadline))
        return _run(compile_command, deadline)
    reader = ReadContext(roots=[str(control)], limits=dict(CEILINGS))
    temporary = project / ".anechoic_tmp"
    if temporary.is_symlink() or not temporary.is_dir():
        raise ValueError("Native Model staging root is unavailable")
    with TemporaryDirectory(
        prefix="anechoic-image-model-", dir=temporary
    ) as stage:
        staged = Path(stage) / ONTOLOGY
        staged.mkdir()
        hashes = _stage_sources(reader, source, staged)
        selected = None
        if previous is not None:
            selected = previous_claims(
                staged, previous, timeout=_remaining(deadline)
            )
        fingerprint = _run([*compile_command, str(staged.parent)], deadline)
        if previous is not None:
            records = json.loads((staged.parent / "model.json").read_text())[
                "declarations"
            ]
            names = {
                Path(location.rsplit("@", 1)[0]).name
                for location, _, _ in records
            }
            if selected != [[name, hashes[name]] for name in sorted(names)]:
                raise ValueError(
                    "Previous image selection does not match "
                    "the current native Model sources"
                )
        if reader.currentness()["state"] != "unchanged":
            raise ValueError("Native Model sources changed during refresh")
        return fingerprint


def _close_process(selector, process):
    if selector is not None:
        selector.close()
    if process.stdout is not None:
        process.stdout.close()
    if process.poll() is None:
        try:
            process.kill()
            process.wait(timeout=runtime_timeout("shutdown"))
        except OSError, subprocess.TimeoutExpired:
            pass


def _codec_mounts(component, details):
    """Mount carrier codecs with their Package-relative import paths."""
    codec_paths = (
        "carriers/content/carrier_read__pub.py",
        "carriers/content/carrier_syntax__pub.py",
        "carriers/content/carrier_compat__pub.py",
        "carriers/content/content_records__pub.py",
        "carriers/content/markdown_content__pub.py",
        "carriers/carriers__shared.py",
        "carriers/header/native_carrier_header__pub.py",
        "carriers/header/native_carrier_header_validation.py",
        "carriers/concern/concern_path__pub.py",
        "sources/inventory/source_row__pub.py",
        "model/notation/subject_notation__pub.py",
        "model/notation/subject_notation_expression.py",
        "model/notation/subject_notation_profiles.py",
        "model/notation/subject_notation_render.py",
        "model/notation/subject_notation_types.py",
        "model/notation/legacy/_subject_expression_paths.py",
        "model/notation/legacy/subject_notation_legacy.py",
    )
    studio_codecs = (
        "_carrier_read.py",
        "_carrier_syntax.py",
        "_carrier_compat.py",
        "_content_records.py",
        "_markdown_content.py",
        "_status_values.py",
    )
    studio_libraries = Path("ENGINE_STUDIO_C200/LIBRARIES")
    codec_root = PROGRAMMATIC / "FEATURE_TOOLS/ADAPTERS_C30"
    entrypoint = details["Config"].get("Entrypoint") or ()
    previous_engine = (
        PREVIOUS_ENGINE
        if any(
            isinstance(argument, str)
            and argument.startswith(PREVIOUS_ENGINE + "/")
            for argument in entrypoint
        )
        else ENGINE
    )
    destination = (
        Path("/workspace")
        / previous_engine
        / codec_root.relative_to(ENGINE_ROOT)
    )
    codec_mounts = []
    for source_root, destination_root, names in (
        (codec_root, destination, codec_paths),
        (
            ROOT / studio_libraries,
            Path("/workspace") / studio_libraries,
            studio_codecs,
        ),
    ):
        for name in names:
            staged = component.parent / Path(name).name
            shutil.copyfile(source_root / name, staged)
            codec_mounts.extend(
                (
                    "--mount",
                    f"type=bind,src={staged},dst={destination_root / name},readonly",
                )
            )
    return codec_mounts


if __name__ == "__main__":
    unbounded = sys.argv[3] == "none" and runtime_timeout("build") is None
    timeout = None if unbounded else float(sys.argv[3])
    print(
        stage_model(
            Path(sys.argv[1]),
            Path(sys.argv[2]),
            timeout,
            sys.argv[4] if len(sys.argv) == 5 else None,
        )
    )
