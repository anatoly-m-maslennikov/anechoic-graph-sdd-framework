"""Validate the selected Project without changing it."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.inventory__shared \
    import capture_native  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.\
    PROJECT_SUPPORT.PROJECT_SELECTION.\
    PROJECT_SELECTION__shared import (
    discover_native_project,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.\
    ATOM_LIFECYCLE.NATIVE_LIFECYCLE.\
    NATIVE_LIFECYCLE__shared import (
    bind_status_specifications,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.MANIFEST_RUNTIME_C62.model_host_CS2.\
    model_host_CS2__shared \
    import reviewed_native_model  # fmt: skip


class ReleaseInputsTests(unittest.TestCase):
    def test_selected_project_is_admitted(self):
        selection = discover_native_project(
            Path.cwd(),
            manifest_validator=lambda: (
                reviewed_native_model().validate_manifest
            ),
        )
        module = "FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.compile_project__pub"
        with TemporaryDirectory(
            prefix="anechoic-release-inputs-"
        ) as generation:
            result = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-P",
                    "-m",
                    module,
                    str(selection.root),
                    selection.control_relative.as_posix(),
                    selection.manifest_sha256,
                    generation,
                    "--build-model",
                ],
                env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)},
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(0, result.returncode, result.stderr)
        capture = capture_native(selection)
        self.assertFalse(capture.errors, capture.errors)
        bind_status_specifications(selection, current_rows=capture.atoms)()
