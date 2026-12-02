"""Exercise the Kernel with the real compiler and source watcher."""

from unittest.mock import NonCallableMock

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from ..runtime import run_manifest_runtime
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.structure__shared import (
    read_structure,
)

from .kernel_probe import (
    kernel_process,
    wait_ready,
)  # noqa: E402


from .manifest_runtime_fixtures import (
    _runtime_fixture,
    _runtime_observers,
    _tamper_recorder,
)
from .manifest_runtime_assertions import ManifestRuntimeAssertions


ROOT = Path(__file__).resolve().parents[7]
ENGINE = ROOT / "LAYER_4_ENGINE_STUDIO_C14"
PROGRAMMATIC = ENGINE / "FEATURE_PROGRAMMATIC"


class ManifestRuntimeTests(ManifestRuntimeAssertions, unittest.TestCase):
    def test_kernel_entry_loads_only_its_runtime_and_shared_packages(self):
        script = """
import sys
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59 import kernel_process

studio = "FEATURE_PROGRAMMATIC."
allowed = (
    studio + "KERNEL_MIXER_C59",
    studio + "FEATURE_TOOLS.ADAPTERS_C30",
    studio + "runtime_contracts",
    studio + "kernel_http_contract",
    studio + "realization_contracts",
)
implementations = [
    name for name in sys.modules
    if name.startswith(studio) and name.count(".") > 1
    and not any(name == root or name.startswith(root + ".") for root in allowed)
]
assert not implementations, implementations
"""
        subprocess.run(
            [sys.executable, "-B", "-c", script],
            env={**os.environ, "PYTHONPATH": str(ENGINE)},
            cwd=ROOT,
            check=True,
        )

    def test_startup_compiler_waits_for_worker_in_every_environment(self):
        switch = "ANECHOIC_TEST_IMAGE_DEADLINES"
        with (
            tempfile.TemporaryDirectory() as temporary,
            patch.dict(os.environ, {"ANECHOIC_RUNTIME_NAMESPACE": "docker"}),
        ):
            root = Path(temporary).resolve()
            control = root / "_anechoic"
            control.mkdir()
            selection = NonCallableMock(
                spec_set=[
                    "root",
                    "control_root",
                    "control_relative",
                    "manifest_sha256",
                ],
                root=root,
                control_root=control,
                control_relative=Path("_anechoic"),
                manifest_sha256="a" * 64,
            )
            result = subprocess.CompletedProcess(
                [], 1, stdout=b"", stderr=b"compiler failed"
            )
            orchestrator = NonCallableMock(
                spec_set=["run_worker"], run_worker=Mock(return_value=result)
            )
            os.environ.pop(switch, None)
            for setting in (None, "1", "0"):
                if setting is not None:
                    os.environ[switch] = setting
                with (
                    self.subTest(setting=setting),
                    self.assertRaisesRegex(RuntimeError, "compiler failed"),
                ):
                    with run_manifest_runtime(
                        selection, orchestrator=orchestrator
                    ):
                        self.fail("A failed compiler must not yield")
                self.assertIsNone(
                    orchestrator.run_worker.call_args.kwargs["timeout"]
                )

    def test_startup_rejects_tampered_generation_before_yield(self):
        for target in ("descriptor", "module", "structure", "fingerprint"):
            with (
                self.subTest(target=target),
                tempfile.TemporaryDirectory() as temporary,
            ):
                root = Path(temporary).resolve()
                *_, selection = _runtime_fixture(root)
                generations = []
                record_process = _tamper_recorder(target, generations)

                with (
                    patch.dict(
                        "os.environ", {"ANECHOIC_RUNTIME_NAMESPACE": "docker"}
                    ),
                    patch.object(
                        subprocess, "Popen", side_effect=record_process
                    ),
                ):
                    with self.assertRaisesRegex(
                        ValueError,
                        "model (descriptor |module )?hash mismatch|"
                        "components must be an object",
                    ):
                        with run_manifest_runtime(selection):
                            self.fail(
                                "A tampered generation must not be yielded"
                            )
                self.assertEqual(1, len(generations))
                self.assertFalse(generations[0].exists())

    def test_real_compiler_reloads_and_keeps_last_valid_snapshot(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            control, ontology, component, original, model, selection = (
                _runtime_fixture(root)
            )
            failed, processes, builders, record_process = _runtime_observers()
            with (
                patch.dict(
                    "os.environ", {"ANECHOIC_RUNTIME_NAMESPACE": "docker"}
                ),
                patch.object(subprocess, "Popen", side_effect=record_process),
            ):
                with run_manifest_runtime(selection) as (
                    generation,
                    active,
                    bound_model,
                ):
                    descriptor = self._assert_generation(
                        generation, model, bound_model, builders, processes
                    )
                    self._assert_watcher_filter(control, builders)
                    failed.clear()
                    self._assert_refresh(
                        active,
                        control,
                        ontology,
                        component,
                        original,
                        failed,
                        descriptor,
                        generation,
                    )
                previous_builders = len(builders)
                with run_manifest_runtime(selection) as (
                    _,
                    active,
                    bound_model,
                ):
                    self.assertEqual(previous_builders + 1, len(builders))
                    self.assertEqual([], processes)
                    self.assertNotEqual(
                        descriptor["model_sha256"],
                        read_structure(active).model_sha256,
                    )

    def test_kernel_reports_worker_outcomes(self):
        with tempfile.TemporaryDirectory(
            prefix="c62-", dir="/tmp"
        ) as temporary:
            root = Path(temporary).resolve()
            _, _, component, original, _, selection = _runtime_fixture(root)
            environment = {
                **{**os.environ, "PYTHONPATH": str(ENGINE)},
                "ANECHOIC_RUNTIME_NAMESPACE": "docker",
                "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY": str(
                    os.environ.get("ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY")
                    or ROOT / ".anechoic_tmp/workbench/extensions"
                ),
            }
            with kernel_process(root, selection, environment) as (
                process,
                client,
                instance,
                log,
            ):
                wait_ready(process, client, log, root / "kernel.sock")
                self._assert_worker(
                    client, instance, "model_build", "completed"
                )
                self._check_worker_changes(
                    client,
                    instance,
                    root / ".anechoic_tmp/manifest_runtime",
                    component,
                    original,
                )

    def test_kernel_rejects_changed_binding(self):
        with tempfile.TemporaryDirectory(
            prefix="c62-", dir="/tmp"
        ) as temporary:
            root = Path(temporary).resolve()
            *_, selection = _runtime_fixture(root)
            with kernel_process(
                root,
                selection,
                {**os.environ, "PYTHONPATH": str(ENGINE)},
                digest="b" * 64,
            ) as (process, _, _, log):
                process.wait(timeout=30)
                log.seek(0)
                self.assertNotEqual(0, process.returncode)
                self.assertIn("Project binding changed", log.read())


if __name__ == "__main__":
    unittest.main()
