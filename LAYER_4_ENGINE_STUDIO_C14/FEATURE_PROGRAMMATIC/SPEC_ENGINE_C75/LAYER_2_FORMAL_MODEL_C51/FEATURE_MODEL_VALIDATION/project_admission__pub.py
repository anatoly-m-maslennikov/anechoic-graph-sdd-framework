"""Admit one Project per JSON-lines request using the reviewed Model."""

from contextlib import ExitStack, suppress
from dataclasses import asdict
import atexit
import json
import os
import signal
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Lock

from .model_generation__pub import open_admitted_model
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.selection.selection__shared import (
    discover_native_project,
    rebind_native_selection,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.project__shared import (
    ProjectSelectionError,
    mcp_tool_blacklist,
)

_ENGINE = Path(__file__).resolve().parents[4]
_ROOT = _ENGINE.parent
_COMPILER = (
    "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.LAYER_2_FORMAL_MODEL_C51."
    "FEATURE_FORMAL_MODEL_GENERATOR."
    "manifest_compiler_CS1.image_model_compile"
)
_lock = Lock()
_stack = ExitStack()
_model = None
_compiler_job = None
_compiler_spawning = False
_stopping = False
atexit.register(_stack.close)


def _stop_compiler():
    if _compiler_job is not None:
        with suppress(ProcessLookupError):
            _compiler_job.kill()


def _request_stop(_signum, _frame):
    global _stopping
    if _stopping:
        return
    _stopping = True
    if _compiler_job is None and not _compiler_spawning:
        raise KeyboardInterrupt
    _stop_compiler()


def _launch_compiler(argv):
    global _compiler_job, _compiler_spawning
    _compiler_spawning = True
    try:
        if _stopping:
            raise RuntimeError("Project admission is stopping")
        _compiler_job = subprocess.Popen(
            argv,
            cwd=_ROOT,
            env={**os.environ, "PYTHONPATH": str(_ENGINE)},
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
        )
        return _compiler_job
    finally:
        _compiler_spawning = False


def _compile_reviewed_model(generation):
    global _compiler_job
    if _stopping:
        raise RuntimeError("Project admission is stopping")
    argv = [
        sys.executable,
        "-B",
        "-P",
        "-m",
        _COMPILER,
        str(generation),
        "--attest-model",
    ]
    process = _launch_compiler(argv)
    try:
        if _stopping:
            _stop_compiler()
        stdout, _ = process.communicate()
        if _stopping:
            raise RuntimeError("Project admission stopped during Model build")
        if process.returncode:
            raise subprocess.CalledProcessError(
                process.returncode, argv, output=stdout
            )
        return json.loads(stdout)
    finally:
        if process.returncode is None:
            _stop_compiler()
        process.wait()
        if process.stdout is not None:
            process.stdout.close()
        _compiler_job = None


def reviewed_model():
    """Compile and hold an attested reviewed Model for this process."""
    global _model
    with _lock:
        if _model is None:
            with TemporaryDirectory(
                prefix="anechoic-beta-reviewed-model-"
            ) as directory:
                generation = Path(directory).resolve()
                attestation = _compile_reviewed_model(generation)
                _model = _stack.enter_context(
                    open_admitted_model(
                        generation,
                        attestation["model_sha256"],
                        attestation["descriptor_sha256"],
                    )
                )
        return _model


def select_runtime_project(
    project_root, control_root=None, *, instance_id=None, host_root=None
):
    selection = discover_native_project(
        project_root,
        control_root,
        manifest_validator=lambda: reviewed_model().validate_manifest,
    )
    if host_root is not None and instance_id is None:
        raise ProjectSelectionError(
            "Host Project binding requires an explicit instance identity"
        )
    if instance_id is not None:
        selection = rebind_native_selection(
            selection, instance_id, host_root=host_root
        )
    return selection


def _selection(encoded):
    value = json.loads(encoded)
    if (
        not isinstance(value, dict)
        or set(value)
        != {"project_root", "control_root", "instance_id", "host_root"}
        or not isinstance(value["project_root"], str)
        or any(
            value[key] is not None and not isinstance(value[key], str)
            for key in ("control_root", "instance_id", "host_root")
        )
    ):
        raise ProjectSelectionError("Invalid Project admission request")
    selection = asdict(select_runtime_project(**value))
    del selection["structure_snapshot"]
    selection["tool_blacklist"] = sorted(
        mcp_tool_blacklist(selection["parameters"])
    )
    selection["release_workflows_enabled"] = (
        selection["parameters"]
        .get("project_mcp", {})
        .get("release_workflows_enabled")
        is True
    )
    for key in (
        "root",
        "control_root",
        "control_relative",
        "manifest_path",
        "host_root",
    ):
        if selection[key] is not None:
            selection[key] = str(selection[key])
    return selection


def main(*, restore_handlers=True):
    global _stopping
    prior = {}
    try:
        prior[signal.SIGTERM] = signal.signal(signal.SIGTERM, _request_stop)
        prior[signal.SIGINT] = signal.signal(signal.SIGINT, _request_stop)
        _serve()
    except KeyboardInterrupt:
        pass
    finally:
        if restore_handlers:
            for signum, handler in prior.items():
                signal.signal(signum, handler)
        else:
            _stopping = True


def _serve():
    for line in sys.stdin.buffer:
        if _stopping:
            break
        try:
            response = {"result": _selection(line)}
        except ProjectSelectionError as error:
            response = {
                "error": {
                    "code": "project_selection_error",
                    "message": str(error),
                }
            }
        except ValueError:
            response = {
                "error": {
                    "code": "project_selection_error",
                    "message": "Invalid Project admission request",
                }
            }
        if _stopping:
            break
        print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main(restore_handlers=False)
