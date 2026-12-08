"""Replay a numbered Component change without moving authority in place."""

from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from unittest import TestCase

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.component_folder_moves.move_plan import (
    _move,
    preview,
)


class ComponentFolderMovesTests(TestCase):
    def test_patch_moves_folders_and_updates_exact_live_paths(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self._git(root, "init", "--quiet")
        old, new = (
            "LAYER_5_QUALITY_ASSURANCE_C223",
            "LAYER_6_QUALITY_ASSURANCE_C223",
        )
        control = Path("_anechoic_example")
        files = {
            root
            / old
            / (old + "__spec_bind.yaml"): "implements: [EX-S-2@3]\n",
            root / old / "entry.py": "def validate():\n    return True\n",
            root / old / (old + "__tests") / "test_entry.py": "pass\n",
            root / "client.py": f"from {old}.entry import validate\n",
            root / "README.md": f"[QA]({old}/entry.py)\n",
            root / control / old / "solution.md": "# A solution\n",
            root / control / "__TICKETS/TASKS/task.md": (
                "---\natom_family: TKT\nstate:\n  status: active\n"
                "  updated_at: '2026-11-01T00:00:00+00:00'\n---\n"
                f"Evidence: `{old}/entry.py`\n[Current](../../../{old}/entry.py)\n"
            ),
            root / control / "manifest.md": (
                "---\natom_family: SPEC\nstate:\n  status: active\n---\n"
                f"[Entrypoint]({old}/entry.py)\n"
            ),
            root
            / control
            / "09_archived"
            / "historical.md": f"Former path {old}\n",
        }
        for path, source in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(source)
        self._git(root, "add", ".")
        self._git(root, "commit", "--quiet", "-m", "fixture")
        plan, patch = preview(
            root,
            "HEAD",
            (_move(f"{old}={new}"), _move(f"{control / old}={control / new}")),
        )
        self.assertTrue((root / old / "entry.py").exists())
        self.assertEqual(4, plan["moved_files"])
        self.assertIn(str(control / "manifest.md"), plan["review_paths"])
        self._git(root, "apply", "--check", "--index", "-", data=patch)
        self._git(root, "apply", "--index", "-", data=patch)
        self.assertIn(f"from {new}.entry", (root / "client.py").read_text())
        self.assertIn(f"({new}/entry.py)", (root / "README.md").read_text())
        self.assertTrue((root / control / new / "solution.md").is_file())
        self.assertTrue(
            (root / new / (new + "__tests") / "test_entry.py").is_file()
        )
        self.assertEqual(
            "implements: [EX-S-2@3]\n",
            (root / new / (new + "__spec_bind.yaml")).read_text(),
        )
        self.assertIn(old, (root / control / "manifest.md").read_text())
        self.assertIn(
            old, (root / control / "09_archived/historical.md").read_text()
        )
        ticket = (root / control / "__TICKETS/TASKS/task.md").read_text()
        self.assertIn(f"`{old}/entry.py`", ticket)
        self.assertIn(f"[Current](../../../{new}/entry.py)", ticket)
        self.assertNotIn("2026-11-01T00:00:00+00:00", ticket)

    def test_reparents_test_gates_and_preserves_relative_link_target(self):
        root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self._git(root, "init", "--quiet")
        old = Path("LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27")
        new = Path("LAYER_6_RELEASE_C27")
        child = Path("LAYER_1_TEST_GATES_C96")
        qa = Path("LAYER_5_QUALITY_ASSURANCE_C223") / child
        (root / old / child).mkdir(parents=True)
        (root / old / "release.py").write_text("pass\n")
        (root / old / child / "bound.py").write_text(
            "from pathlib import Path\nROOT = Path(__file__).resolve().parents[3]\n"
        )
        (root / old / child / "README.md").write_text(
            "[Release](../release.py)\n"
        )
        dotted = ".".join((*old.parts, child.name))
        (root / "caller.py").write_text(f"from {dotted}.entry import run\n")
        self._git(root, "add", ".")
        self._git(root, "commit", "--quiet", "-m", "fixture")
        _, patch = preview(
            root, "HEAD", (_move(f"{old}={new}"), _move(f"{old / child}={qa}"))
        )
        self._git(root, "apply", "--index", "-", data=patch)
        self.assertTrue((root / new / "release.py").exists())
        self.assertEqual(
            "[Release](../../LAYER_6_RELEASE_C27/release.py)\n",
            (root / qa / "README.md").read_text(),
        )
        self.assertIn(".parents[2]", (root / qa / "bound.py").read_text())
        self.assertIn(
            "from LAYER_5_QUALITY_ASSURANCE_C223.",
            (root / "caller.py").read_text(),
        )

    def test_refuses_a_change_of_component_identity(self):
        with self.assertRaisesRegex(ValueError, "numbered Component move"):
            _move(
                "LAYER_5_QUALITY_ASSURANCE_C223=LAYER_6_QUALITY_ASSURANCE_C224"
            )

    @staticmethod
    def _git(root, *args, data=None):
        subprocess.run(
            (
                "git",
                "-C",
                str(root),
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                *args,
            ),
            input=data,
            check=True,
            capture_output=True,
        )
