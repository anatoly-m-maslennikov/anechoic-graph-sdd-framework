"""Exercise migration end to end on disposable Git checkouts."""

import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT = Path(__file__).with_name("migrate_atom_templates.py").resolve()
BODY = "\n## Summary\n\nSummary\n\n## Meaning\n\nKeep this.\n\n## Formal Declaration\n\n```lean\n-- ## formal manifest\ndef example := 1\n```\n"


def atom(ident, body=BODY, template="node_declaration", status="active"):
    return (
        f"---\natom_family: SPEC\natom_id: {ident}\ncontext:\n"
        f"  template: {template}  # keep this comment\nstate:\n"
        f"  status: {status}\n  version: 1\n---\n{body}"
    ).encode()


class MigrationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "project"
        self.control = self.root / "_anechoic_anechoic"
        self.control.mkdir(parents=True)
        self.git("init", "-q")
        self.model = Path(self.tmp.name) / "model.json"
        self.model.write_text(
            json.dumps(
                {
                    "templates": [
                        {
                            "id": "node_declaration",
                            "scope": "model",
                            "sections": ["Meaning", "Formal Declaration"],
                        }
                    ]
                }
            )
        )

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args])

    def checkpoint(self):
        self.git("add", ".")
        self.git(
            "-c",
            "user.name=Fixture",
            "-c",
            "user.email=fixture@example.test",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            "checkpoint",
        )

    def run_migration(self, *args, status=0):
        process = subprocess.run(
            [
                sys.executable,
                "-B",
                SCRIPT,
                "--project-root",
                self.root,
                "--model",
                self.model,
                *args,
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(process.returncode, status, process.stderr)
        return json.loads(process.stdout)

    def test_preview_apply_preserves_bytes_and_excludes_archives(self):
        source = self.root / "AN-S-1--fixture.md"
        canonical = atom("AN-S-1").replace(b"\n", b"\r\n")
        original = canonical.replace(b"## Formal Declaration", b"## Formal Manifest")
        original = original.replace(b"node_declaration", b"'Node Declaration'")
        source.write_bytes(original)
        in_archive = self.control / "09_archived" / "AN-S-2@1--never-read.md"
        in_archive.parent.mkdir()
        in_archive.write_bytes(b"not valid YAML")
        archived = self.control / "AN-S-3--archived-by-status.md"
        archived.write_bytes(atom("AN-S-3", status="archived"))
        self.checkpoint()

        proposal = self.run_migration("--diff")
        self.assertEqual(source.read_bytes(), original)
        self.assertEqual(
            proposal["archived_by_status"], [str(archived.relative_to(self.root))]
        )
        self.assertEqual(len(proposal["changes"]), 1)
        self.run_migration("--apply", proposal["plan_sha256"])
        self.assertEqual(
            source.read_bytes(),
            canonical.replace(b"node_declaration", b"'node_declaration'"),
        )
        self.assertEqual(in_archive.read_bytes(), b"not valid YAML")
        self.assertEqual(archived.read_bytes(), atom("AN-S-3", status="archived"))
        self.assertEqual(self.run_migration()["changes"], [])

    def test_any_blocker_prevents_batch_and_review_can_supply_replacement(self):
        path = self.control / "AN-S-4-NODE_MANIFEST--fixture.md"
        bad = atom("AN-S-4", template="node_manifest")
        path.write_bytes(bad)
        auto = self.control / "AN-S-5--fixture.md"
        original_auto = atom("AN-S-5", BODY.replace("## Meaning", "## MEANING"))
        auto.write_bytes(original_auto)
        self.checkpoint()
        proposal = self.run_migration(status=2)
        self.assertEqual(len(proposal["changes"]), 1)
        self.run_migration("--apply", proposal["plan_sha256"], status=2)
        self.assertEqual(auto.read_bytes(), original_auto)

        manifest = Path(self.tmp.name) / "review.json"
        new_name = "AN-S-4-NODE_DECLARATION--fixture.md"
        rel = path.relative_to(self.root).as_posix()
        manifest.write_text(
            json.dumps(
                {
                    rel: {
                        "before": hashlib.sha256(bad).hexdigest(),
                        "file": "replacement.md",
                        "name": new_name,
                    }
                }
            )
        )
        revised = manifest.with_name("replacement.md")
        revised.write_bytes(atom("AN-S-999"))
        self.assertIn(
            "Header fields",
            self.run_migration("--replacements", manifest, status=2)["blocked"][rel],
        )
        revised.write_bytes(atom("AN-S-4"))
        proposal = self.run_migration("--replacements", manifest)
        self.run_migration(
            "--replacements", manifest, "--apply", proposal["plan_sha256"]
        )
        self.assertFalse(path.exists())
        self.assertEqual(path.with_name(new_name).read_bytes(), atom("AN-S-4"))
        self.assertEqual(auto.read_bytes(), atom("AN-S-5"))

    def test_dirty_checkout_and_stale_plan_never_write(self):
        path = self.control / "AN-S-6--fixture.md"
        raw = atom("AN-S-6", BODY.replace("## Meaning", "## MEANING"))
        path.write_bytes(raw)
        self.checkpoint()
        proposal = self.run_migration()
        self.run_migration("--apply", "stale", status=1)
        self.assertEqual(path.read_bytes(), raw)
        (self.control / "notes.txt").write_text("not committed")
        self.run_migration("--apply", proposal["plan_sha256"], status=1)
        self.assertEqual(path.read_bytes(), raw)


if __name__ == "__main__":
    unittest.main()
