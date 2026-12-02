"""Check the standalone Component declaration and source boundary."""

import ast
import re
import shutil
import subprocess
import unittest
from pathlib import Path

COMPONENT = Path(__file__).resolve().parents[1]
ROOT = COMPONENT.parents[2]
FORMAL = (
    ROOT
    / "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15"
)
MANIFEST = (
    FORMAL
    / "01_draft/AN-S-5259@1-draft-SPEC-COMPONENT_MANIFEST--declare-db-kernel-beta.md"
)


class Isolation(unittest.TestCase):
    def test_declared_boundary_and_identity(self):
        text = MANIFEST.read_text()
        blocks = text.split("```python")[1:]
        self.assertEqual(len(blocks), 2)
        for block in blocks:
            ast.parse(block.split("```", 1)[0])
        identity = re.search(r"component_id='(C\d+)'", blocks[0]).group(1)
        self.assertEqual(identity, "C115")
        boundary = ast.literal_eval(blocks[1].split("```", 1)[0].strip())
        self.assertEqual(
            boundary["process"],
            {
                "runtime": True,
                "layer": 0,
                "peer_access": "peer-closed",
                "entry_points": ["database_read", "database_write"],
            },
        )
        self.assertEqual(
            boundary["code"],
            {
                "peer_access": "peer-closed",
                "imports": {"only": []},
                "exports": {},
            },
        )
        self.assertEqual(boundary["io"]["client"], [])
        self.assertEqual(
            set(boundary["io"]["server"]), {"database_read", "database_write"}
        )
        self.assertEqual(
            boundary["io"]["server"]["database_read"]["routes"],
            {
                name: "POST /database/" + name.replace("_", "-")
                for name in (
                    "atom_basis",
                    "lifecycle_catalog",
                    "lifecycle_atom_path",
                )
            },
        )
        self.assertEqual(
            boundary["io"]["server"]["database_write"]["routes"],
            {
                f"{operation}_{action}": f"POST /database/{operation.replace('_', '-')}/{action}"
                for operation in ("startup_publication", "atom_publication")
                for action in ("stage", "seal", "commit", "discard")
            },
        )
        for endpoint in boundary["io"]["server"].values():
            self.assertEqual(endpoint["excluded_callers"], ["C21", "C46"])
        self.assertEqual(
            boundary["state"]["channels"], {"RUNTIME_SCRATCH": "rw"}
        )
        self.assertIn("MCP (C21) and the IWE Console frontend (C46)", text)
        self.assertIn("Studio keeps Current selected", text)
        drafts = FORMAL / "DB_KERNEL_beta_C115/01_draft"
        contract = (
            drafts
            / "AN-S-5260@1-draft-SPEC-COMPONENT_CONTRACT--serve-one-project-database.md"
        ).read_text()
        solution = (
            drafts
            / "AN-S-5261@1-draft-DES-SOLUTION--serve-project-sql-through-rust.md"
        ).read_text()
        for draft in (contract, solution):
            self.assertIn("component: C115", draft)
            self.assertIn("MCP", draft)
            self.assertIn("IWE Console frontend", draft)
            self.assertIn("Current", draft)
        self.assertIn("AN-S-5259@1-draft", contract)
        self.assertIn("AN-S-5260@1-draft", solution)
        for path in (ROOT / "_anechoic_anechoic").rglob("*MANIFEST*.md"):
            if path == MANIFEST or "09_archived" in path.parts:
                continue
            if (
                "COMPONENT_MANIFEST" not in path.name
                and "COMPONENT_SEED_MANIFEST" not in path.name
            ):
                continue
            self.assertNotRegex(
                path.read_text(errors="replace"),
                rf"component_id\s*=\s*['\"]{identity}['\"]",
            )

    def test_owned_sources_have_no_component_imports(self):
        standard = {
            "ast",
            "base64",
            "copy",
            "hashlib",
            "http",
            "json",
            "os",
            "pathlib",
            "re",
            "shutil",
            "socket",
            "subprocess",
            "tempfile",
            "threading",
            "time",
            "unittest",
            "uuid",
        }
        for path in COMPONENT.rglob("*.py"):
            for node in ast.walk(
                ast.parse(path.read_text(), filename=str(path))
            ):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertIn(
                            alias.name.split(".")[0], standard, str(path)
                        )
                elif isinstance(node, ast.ImportFrom):
                    self.assertEqual(node.level, 0, str(path))
                    if (
                        path.parent == COMPONENT / "tests"
                        and node.module == "test_process"
                    ):
                        continue
                    self.assertIn(
                        (node.module or "").split(".")[0], standard, str(path)
                    )
                elif isinstance(node, ast.Call) and isinstance(
                    node.func, ast.Name
                ):
                    self.assertNotIn(
                        node.func.id, {"__import__", "eval", "exec"}, str(path)
                    )
        for path in COMPONENT.rglob("*.rs"):
            text = path.read_text()
            for forbidden in (
                "FEATURE_PROGRAMMATIC",
                "KERNEL_MIXER",
                "runtime_contracts",
                "kernel_http_contract",
                "TcpStream",
                "Command::new",
            ):
                self.assertNotIn(forbidden, text, str(path))

    @unittest.skipUnless(
        shutil.which("rg"), "ripgrep is required for the reverse-source scan"
    )
    def test_no_incoming_implementation_references(self):
        for reference in (COMPONENT.name, "anechoic-db-kernel-beta"):
            scan = subprocess.run(
                [
                    "rg",
                    "-l",
                    "-F",
                    reference,
                    "LAYER_4_ENGINE_STUDIO_C14",
                    "--glob",
                    "!**/DB_KERNEL_beta_C115/**",
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(
                (scan.returncode, scan.stdout),
                (1, ""),
                scan.stderr + scan.stdout,
            )


if __name__ == "__main__":
    unittest.main()
