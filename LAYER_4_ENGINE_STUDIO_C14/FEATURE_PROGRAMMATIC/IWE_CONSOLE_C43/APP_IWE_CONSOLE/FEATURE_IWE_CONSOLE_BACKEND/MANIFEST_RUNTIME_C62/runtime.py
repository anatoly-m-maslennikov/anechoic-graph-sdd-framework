"""Host one Project's Model and Structure in the calling process."""

from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Event, Thread

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.watch.watch__shared import (
    SourceWatcher,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    ARCHIVE_DIRECTORY,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    DRAFT_DIRECTORY,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    READY_DIRECTORY,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.settings.project.project__shared import (
    owned_temporary_root,
)
from ..ORCHESTRATOR_C66.ORCHESTRATOR_C66__shared import Orchestrator
from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    open_model_binding,
)
from .process import _CODE_ROOT, _command, _environment
from .structure_host_CS3.structure_host_CS3__shared import publish_structure
from runtime_settings_CS7.runtime_settings_CS7__public import runtime_timeout

_COMPONENT_PATH = re.compile(r"(?!__).+_C[0-9]+$")


def _compile(selection, generation, *options, orchestrator, committed=None):
    model_build = "--build-model" in options or (
        committed is not None and committed["model_inputs"] is not None
    )
    kind = "model_build" if model_build else "structure_refresh"
    if "--formal-inputs" in options:
        kind = "formal_inputs"
    timeout = runtime_timeout("request") if kind != "model_build" else None
    result = orchestrator.run_worker(
        kind,
        (
            *_command(
                "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.compile_project__pub"
            ),
            str(selection.root),
            selection.control_relative.as_posix(),
            selection.manifest_sha256,
            str(generation),
            *options,
        ),
        cwd=_CODE_ROOT,
        env=_environment(),
        timeout=timeout,
        **(
            {"input_bytes": json.dumps(committed).encode("utf-8")}
            if committed is not None
            else {}
        ),
    )
    if result.returncode:
        detail = result.stderr.decode(errors="replace").strip().splitlines()
        raise RuntimeError(
            detail[-1] if detail else "Manifest Compiler failed"
        )
    return result.stdout


def compile_committed_generation(
    selection, generation, basis, inputs, *, orchestrator, describe=False
):
    """Dispatch only the admitted snapshot to the short-lived C75 worker."""
    request = {**inputs, "basis": list(basis)}
    output = _compile(
        selection,
        generation,
        "--committed-catalog",
        *(("--formal-inputs",) if describe else ()),
        orchestrator=orchestrator,
        committed=request,
    )
    result = json.loads(output)
    if result.pop("basis") != list(basis):
        raise ValueError("Compiler receipt differs from the committed basis")
    return result


def _relevant(relative, control, manifest):
    if relative is None:
        return False
    path = Path(relative)
    return path == manifest or (
        path.is_relative_to(control)
        and (
            not {
                DRAFT_DIRECTORY,
                READY_DIRECTORY,
                ARCHIVE_DIRECTORY,
                "000_draft",
                "099_archived",
            }.intersection(path.parts)
            and (
                "-COMPONENT_MANIFEST--" in path.name
                or "-PROJECT_MANIFEST--" in path.name
                or "-COMPONENT_SEED_MANIFEST--" in path.name
                or _COMPONENT_PATH.fullmatch(path.name)
            )
        )
    )


def _watch(
    stop,
    watcher,
    selection,
    active,
    model_sha256,
    descriptor_sha256,
    orchestrator,
):
    manifest = selection.manifest_path.relative_to(selection.root)
    while not stop.is_set():
        changes = watcher.changes(timeout=0.2)
        if stop.is_set() or not any(
            _relevant(change[key], selection.control_relative, manifest)
            for change in changes
            for key in ("old_path", "new_path")
        ):
            continue
        try:
            snapshot = _compile(
                selection,
                active.parent,
                "--model-descriptor-sha256",
                descriptor_sha256,
                orchestrator=orchestrator,
            )
            publish_structure(active, model_sha256, snapshot)
        except (
            OSError,
            ValueError,
            RuntimeError,
            subprocess.SubprocessError,
        ) as error:
            print(
                f"Manifest Runtime rebuild failed. {error}",
                file=sys.stderr,
                flush=True,
            )


def _build(selection, generation, orchestrator):
    compiled = json.loads(
        _compile(
            selection,
            generation,
            "--build-model",
            "--attest-model",
            orchestrator=orchestrator,
        )
    )
    descriptor_sha256 = compiled["model_descriptor_sha256"]
    structure = compiled["structure"]
    snapshot = json.dumps(
        structure, separators=(",", ":"), sort_keys=True
    ).encode()
    fingerprint = structure["model_sha256"]
    return descriptor_sha256, snapshot, fingerprint


def _start_watcher(selection):
    watcher = SourceWatcher(
        selection.root,
        selection.control_root,
        watch_root_files=True,
        poll_bind_mount=(
            sys.platform == "darwin"
            or os.environ.get("ANECHOIC_RUNTIME_NAMESPACE") == "docker"
        ),
    )
    watcher.start()
    return watcher


def materialize_committed_model(directory, descriptor):
    model_file = directory / "model.json"
    if not model_file.exists():
        package = directory / "anechoic_runtime_model"
        package.mkdir()
        for name, source in descriptor["module_sources"].items():
            if Path(name).name != name:
                raise ValueError("Invalid Model module name")
            (package / name).write_text(source, encoding="utf-8")
        model_file.write_text(
            json.dumps(descriptor, sort_keys=True), encoding="utf-8"
        )
    return sha256(model_file.read_bytes()).hexdigest()


def open_committed_model(directory, descriptor):
    pin = materialize_committed_model(directory, descriptor)
    return open_model_binding(directory, descriptor["model_sha256"], pin)


def _restore_catalog(generation, retained):
    descriptor = retained["model"]
    snapshot = retained["structure"].encode("utf-8")
    digest = materialize_committed_model(generation, descriptor)
    if (
        sha256(digest.encode("ascii") + snapshot).hexdigest()
        != retained["generation"]
    ):
        raise ValueError("Retained formal catalog attestation differs")
    return digest, snapshot, descriptor["model_sha256"]


@contextmanager
def run_manifest_runtime(
    selection, *, orchestrator=None, watch=True, retained=None
):
    """Yield the compiled Model directory, Structure path, and bound Model."""
    orchestrator = Orchestrator() if orchestrator is None else orchestrator
    parent = owned_temporary_root(selection.root, "manifest_runtime")
    with TemporaryDirectory(dir=parent, prefix="generation-") as directory:
        generation = Path(directory)
        active = generation / "structure.json"
        watcher = _start_watcher(selection) if watch else None
        try:
            digest, snapshot, fingerprint = (
                _build(selection, generation, orchestrator)
                if retained is None
                else _restore_catalog(generation, retained)
            )
            with open_model_binding(generation, fingerprint, digest) as model:
                publish_structure(active, model.fingerprint, snapshot)
                if watcher is None:
                    try:
                        yield generation, active, model
                    finally:
                        orchestrator.stop()
                    return
                stop = Event()
                reload_thread = Thread(
                    target=_watch,
                    args=(
                        stop,
                        watcher,
                        selection,
                        active,
                        model.fingerprint,
                        digest,
                        orchestrator,
                    ),
                )
                reload_thread.start()
                try:
                    yield generation, active, model
                finally:
                    stop.set()
                    orchestrator.stop()
                    reload_thread.join()
        finally:
            if watcher is not None:
                watcher.close()
