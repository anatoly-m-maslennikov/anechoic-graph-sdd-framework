"""Pin the Structure snapshot before lifecycle selects captured rows."""

from FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IWE_CONSOLE_BACKEND.workbench_queries.providers._package__shared import (
    dispatch_lifecycle,
)

from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import NonCallableMock
import tempfile
import unittest

import yaml

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.native_source_rows__pub \
    import capture_native  # fmt: skip


class NativeLifecycleStructurePinningTests(unittest.TestCase):
    def _prepare_manifest(self):
        self.params = {
            "sourceCurrent": {"ref_id": "AN-T-1", "version": 1},
            "changes": {
                "body": "\n# Summary\n\nExample\n\n## Details\n\nNew\n"
            },
        }
        manifest = self.selection.manifest_path
        manifest.write_text(
            (
                "---\nidentity: {atom_id: AN-S-1}\ncontext: {contai"
                "ner: {component: C0}, tier: -1, viewpoint: SPEC, temp"
                "late: project_manifest}\nstate: {status: active, "
                "version: 1}\n---\n## Summary\n\nManifest\n\n## Claim\n\n"
                "### Formal Claim\n\n```python\nfrom anechoic.formal"
                "_claims import declare_entity\nfrom anechoic.mode"
                "l import ProjectManifest\ndeclare_entity(entity_n"
                "ame='Project Manifest', instance=ProjectManifest"
                "(name='Test', prefix='AN', viewpoint_whitelist=['DES'"
                ", 'SPEC']))\n```\n"
            )
        )
        self.selection.manifest_sha256 = sha256(
            manifest.read_bytes()
        ).hexdigest()

    def setUp(self):
        self.root = Path(
            self.enterContext(tempfile.TemporaryDirectory())
        ).resolve()
        (self.root / ".git").mkdir()
        self.control = self.root / ".anechoic_test"
        self.control.mkdir()
        manifest = self.write("AN-S-1-PROJECT_MANIFEST--manifest.md", "AN-S-1")
        self.path = self.write(
            "001_TICKETS/TASKS/AN-T-1-TASK--example.md", "AN-T-1"
        )
        self.selection = NonCallableMock(
            spec_set=[
                "root",
                "control_root",
                "manifest_path",
                "manifest_sha256",
                "manifest_ref",
                "project_prefix",
                "structure_snapshot",
                "parameters",
                "control_relative",
            ],
            root=self.root,
            control_root=self.control,
            manifest_path=manifest,
            manifest_sha256=sha256(manifest.read_bytes()).hexdigest(),
            manifest_ref="AN-S-1@1",
            project_prefix="AN",
        )
        del (
            self.selection.structure_snapshot,
            self.selection.parameters,
            self.selection.control_relative,
        )
        self.rows = capture_native(self.selection).atoms
        self._prepare_manifest()

    def write(
        self, name, identity, *, version=1, status="active", template="task"
    ):
        path = self.control / name
        path.parent.mkdir(parents=True, exist_ok=True)
        header = {
            "identity": {"atom_id": identity},
            "context": {
                "container": {"component": "C0"},
                "template": template,
            },
            "state": {
                "status": status,
                "version": version,
                "updated_at": "2026-01-01",
            },
        }
        path.write_text(
            "---\n"
            + yaml.safe_dump(header)
            + "---\n\n# Summary\n\nExample\n\n## Details\n\nOld\n"
        )
        return path

    def spec(self, name, atom_id, viewpoint="DES", component="C9"):
        path = self.write(name, atom_id)
        header, body = path.read_text().split("---\n", 2)[1:]
        data = yaml.safe_load(header)
        data["context"] = {"container": {"component": component}, "viewpoint": viewpoint}
        path.write_text("---\n" + yaml.safe_dump(data) + "---\n" + body)
        return path

    def _capture_fixture(self, capture, structure_path):
        def write(source_path):
            structure_path.write_text(
                json.dumps(
                    {
                        "model_sha256": "fixture",
                        "project": {
                            "ref": self.selection.manifest_ref,
                            "sha256": self.selection.manifest_sha256,
                        },
                        "components": {
                            "C9": {
                                "parent": "C00",
                                "ref": "AN-S-7@1",
                                "sha256": "fixture",
                                "source_path": source_path,
                                "fields": {"name": "Unit"},
                            }
                        },
                    }
                )
            )

        write("AN-S-7-SPEC-COMPONENT_MANIFEST--unit.md")

        class Capture:
            def __getattr__(self, name):
                return getattr(capture, name)

            @property
            def atoms(self):
                write("OTHER_C8/AN-S-7-SPEC-COMPONENT_MANIFEST--unit.md")
                return capture.atoms

        return Capture()

    def test_lifecycle_pins_structure_before_selecting_rows(self):
        from unittest.mock import patch
        from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (
            NativeQueryInputs,
            NativeQueryOwner,
        )

        self.spec("UNIT_C9/__DES/AN-S-4-DES--example.md", "AN-S-4")
        capture = capture_native(self.selection)
        self.selection.structure_snapshot = self.root / "structure.json"
        self.selection.parameters = {}
        self.selection.control_relative = self.control.relative_to(self.root)
        captured = self._capture_fixture(
            capture, self.selection.structure_snapshot
        )

        owner = NativeQueryOwner(
            self.selection,
            NativeQueryInputs(lambda *args: None, frozenset(), {}),
        )
        owner._store = SimpleNamespace(_available=True)
        owner._capture = captured
        with patch.object(owner, "_refresh_after_write"):
            output = dispatch_lifecycle(
                owner,
                "atom_lifecycle_create_draft",
                {
                    "sourceCurrent": {"ref_id": "AN-S-4", "version": 1},
                },
            )
        self.assertEqual("completed", output["outcome"], output)
        self.assertIn(
            "OTHER_C8", self.selection.structure_snapshot.read_text()
        )
        path = output["savedDraft"]["path"]
        self.assertTrue((self.root / path).is_file(), path)
        self.assertIn("/UNIT_C9/", path)
