"""Exercise native Workflow and status specification binding definitions."""

from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import yaml

TOOLS = Path(__file__).resolve().parents[1]
PROGRAMMATIC = TOOLS.parent
STUDIO = PROGRAMMATIC.parent
sys.path[:0] = [str(TOOLS), str(PROGRAMMATIC)]

# fmt: off
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_TOOLS__shared \
    import (  # noqa: E402
    NativeDefinitionPin,
    bind_native_workflow,
    resolve_native_project,
)
# fmt: on


class NativeWorkflowFixture:
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.control = ".anechoic_anechoic"
        (self.root / self.control).mkdir()
        self.manifest = self._write(
            "AN-S-1-PROJECT_MANIFEST--declare.md",
            {
                "identity": {"atom_id": "AN-S-1"},
                "context": {
                    "container": {"component": "C0"},
                    "tier": -1,
                    "template": "project_manifest",
                },
                "state": {"status": "active", "version": 1},
            },
            "## Claim\n\n### Formal Claim\n\n```python\n"
            "from anechoic.formal_claims import declare_entity\n"
            "from anechoic.model import ProjectManifest\n"
            'declare_entity(entity_name="Project Manifest", '
            'instance=ProjectManifest(name="Anechoic", prefix="AN"))\n'
            "```\n",
        )
        self.selection = resolve_native_project(
            self.root,
            self.control,
            validate_manifest=lambda fields, component: SimpleNamespace(
                **fields
            ),
        )
        self.workflow = self._pin("workflow", "AN-P-1", 3)
        self.step = self._pin("step", "AN-P-2", 2)
        self.action = self._pin("action", "AN-P-3", 1)

    def _write(self, relative, header, body):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"---\n{yaml.safe_dump(header)}---\n\n{body}", encoding="utf-8"
        )
        return path

    def _pin(
        self,
        template,
        atom_id,
        version,
        *,
        relative=None,
        header_id=None,
        status="active",
    ):
        relative = relative or (
            f"{self.control}/_PMETA/{atom_id}-{template.upper()}--fixture.md"
        )
        path = self._write(
            relative,
            {
                "identity": {"atom_id": header_id or atom_id},
                "context": {
                    "template": template,
                    "container": {"component": "C0"},
                },
                "state": {"status": status, "version": version},
            },
            (
                "## Summary\n\nFixture.\n\n```python\nraise "
                "AssertionError('carrier code executed')\n```\n"
            ),
        )
        return NativeDefinitionPin(
            f"{atom_id}@{version}",
            relative,
            sha256(path.read_bytes()).hexdigest(),
        )

    def _bind(self, **changes):
        binding = {
            "workflow": self.workflow,
            "steps": (self.step,),
            "actions": (self.action,),
        }
        return bind_native_workflow(self.selection, **(binding | changes))

    def _status_binding(self):
        methodology = Path("ONTOLOGY_SCORE_C82") / "OCCURRENT_METRONOME_C58"
        source = STUDIO.parent / "_anechoic_anechoic" / methodology
        rows = []
        for atom_id in ("AN-S-1928", "AN-S-1834", "AN-S-1831"):
            (original,) = source.rglob(f"{atom_id}-MTD-*.md")
            raw = original.read_bytes()
            header = yaml.safe_load(raw.split(b"---", 2)[1])
            native = f"{atom_id}@{header['state']['version']}"
            relative = (
                Path(self.control) / methodology / original.relative_to(source)
            )
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
            rows.append(
                {
                    "_exact_ref": native,
                    "status_group": "Current",
                    "source_path": relative.as_posix(),
                    "_source_sha256": sha256(raw).hexdigest(),
                }
            )
        return rows

    def _relocated_status_binding(self):
        rows, pins = [], {}
        for index, kind in enumerate(("workflow", "step", "action"), 1):
            atom_id = f"AN-S-{index + 10}"
            relative = (
                f"{self.control}"
                "/ONTOLOGY_SCORE_C91/OCCURRENT_METRONOME_C58/_DOM/MTD/"
                f"{atom_id}"
                "-MTD-"
                f"{kind.upper()}"
                "--fixture.md"
            )
            path = self._write(
                relative,
                {
                    "identity": {"atom_id": atom_id},
                    "context": {"template": kind, "lens": "DOM/MTD"},
                    "state": {"status": "active", "version": 1},
                },
                "## Summary\n\nFixture.\n",
            )
            raw = path.read_bytes()
            pins[kind] = (
                f"{atom_id}@1",
                sha256(raw.partition(b"\n---\n")[2]).hexdigest(),
            )
            rows.append(
                {
                    "_exact_ref": f"{atom_id}@1",
                    "status_group": "Current",
                    "source_path": relative,
                    "_source_sha256": sha256(raw).hexdigest(),
                }
            )
        return rows, pins
