"""Check the standalone Component declaration and source boundary."""

import ast
import json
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


_STUDIO = "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC"
_C21 = _STUDIO + "/MCP_PATCHBAY_C21/FEATURE_MCP"
_PACKAGING_REFERENCES = {
    _STUDIO
    + "/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/test_release_image_compatibility.py": {
        '+ "/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/"',
        'kernel = ENGINE + "/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115"',
    },
    _C21
    + "/FEATURE_MCP__tests/runtime/images/group_5/launcher_images_test_support.py": {
        '/ "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115"',
    },
    _C21
    + "/FEATURE_MCP__tests/runtime/images/group_5/test_dockerfile_uv_entrypoint.py": {
        'binary = "/usr/local/bin/anechoic-db-kernel-beta"',
        '[f"COPY --from=db_kernel /anechoic-db-kernel-beta {binary}"],',
    },
    _C21
    + "/FEATURE_MCP__tests/runtime/images/group_4/_image_metadata_fixture.py": {
        'if "/DB_KERNEL_beta_C115/" in relative:',
    },
    _C21
    + "/FEATURE_MCP__tests/runtime/images/group_4/_runtime_image_credentials.py": {
        'if "/DB_KERNEL_beta_C115/" in relative:',
    },
    _C21
    + "/FEATURE_MCP__tests/runtime/images/group_4/test_native_image_backend.py": {
        '/ "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115"',
    },
    _C21 + "/docker/image_runtime/runtime_images_common.py": {
        '_C115_ROOT = ENGINE_ROOT + "/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115"',
    },
    _C21 + "/docker/Dockerfile": {
        "COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/Cargo.toml \\",
        "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/Cargo.lock \\",
        "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/rust-toolchain.toml ./",
        "COPY LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/src ./src",
        "&& install -s target/release/anechoic-db-kernel-beta /anechoic-db-kernel-beta",
        "COPY --from=db_kernel /anechoic-db-kernel-beta /usr/local/bin/anechoic-db-kernel-beta",
        "ANECHOIC_C115_BINARY=/usr/local/bin/anechoic-db-kernel-beta \\",
    },
}


def _unapproved_references(references):
    """Authorize each exact published packaging reference at most once."""
    allowed = {
        (path, line)
        for path, lines in _PACKAGING_REFERENCES.items()
        for line in lines
    }
    unapproved = []
    for reference in references:
        if reference in allowed:
            allowed.remove(reference)
        else:
            unapproved.append(reference)
    return unapproved


def _incoming_reference_lines(lines):
    references = []
    for line in lines.splitlines():
        event = json.loads(line)
        if event["type"] == "match":
            match = event["data"]
            references.append(
                (match["path"]["text"], match["lines"]["text"].strip())
            )
    return references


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
        self._assert_database_routes(boundary)
        self.assertEqual(
            boundary["state"]["channels"], {"RUNTIME_SCRATCH": "rw"}
        )
        self.assertIn(
            "C21 and C46 use the C116 HTTP API mediated by C45.", text
        )
        self.assertIn("They have no DB grant,", text)
        self.assertIn("Current remains the default.", text)
        self._assert_draft_contracts(text)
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

    def _assert_draft_contracts(self, text):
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
            self.assertIn("Current", draft)
        normalized_contract = " ".join(contract.split())
        normalized_solution = " ".join(solution.split())
        self.assertIn(
            "C111 retains only its committed catalog and exact-path read access.",
            normalized_contract,
        )
        self.assertIn("they receive no DB client grant", normalized_contract)
        self.assertIn(
            "C115 has no generic write, transaction execution, shared writer or projection publication endpoint.",
            normalized_solution,
        )
        self.assertIn("C111 may not obtain or call a write handle.", text)
        self.assertIn("AN-S-5259@1-draft", contract)
        self.assertIn("AN-S-5260@1-draft", solution)

    def _assert_database_routes(self, boundary):
        self.assertEqual(boundary["io"]["client"], [])
        self.assertEqual(
            set(boundary["io"]["server"]), {"database_read", "database_write"}
        )
        self.assertEqual(
            boundary["io"]["server"]["database_read"]["routes"],
            {
                "atom_basis": "POST /database/atom-basis",
                "rebuild_basis": "POST /database/rebuild-basis",
                "lifecycle_catalog": "POST /database/lifecycle-catalog",
                "lifecycle_atom_path": "POST /database/lifecycle-atom-path",
            },
        )
        self.assertEqual(
            boundary["io"]["server"]["database_write"]["routes"],
            {
                "workbench_operations": "POST /database",
                "startup_publication_stage": "POST /database/startup-publication/stage",
                "startup_publication_seal": "POST /database/startup-publication/seal",
                "startup_publication_commit": "POST /database/startup-publication/commit",
                "startup_publication_discard": "POST /database/startup-publication/discard",
                "atom_publication_stage": "POST /database/atom-publication/stage",
                "atom_publication_seal": "POST /database/atom-publication/seal",
                "atom_publication_commit": "POST /database/atom-publication/commit",
                "atom_publication_discard": "POST /database/atom-publication/discard",
                "rebuild_publication_stage": "POST /database/rebuild-publication/stage",
                "rebuild_publication_seal": "POST /database/rebuild-publication/seal",
                "rebuild_publication_commit": "POST /database/rebuild-publication/commit",
                "rebuild_publication_discard": "POST /database/rebuild-publication/discard",
            },
        )
        for endpoint in boundary["io"]["server"].values():
            self.assertEqual(endpoint["excluded_callers"], ["C21", "C46"])

    def test_owned_sources_have_no_component_imports(self):
        standard = {
            "ast",
            "base64",
            "copy",
            "functools",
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
                    if path.parent == COMPONENT / "tests" and node.module in {
                        "test_process",
                        "c115_test_contract",
                        "c115_startup_cases",
                        "c115_fixture_support",
                        "c115_fixture_sync",
                        "c115_process_boundary",
                        "c115_projection_cases",
                        "c115_atom_replay",
                        "c115_atom_replay_part1",
                        "c115_atom_replay_part2",
                        "c115_current_startup_support",
                        "c115_wire_cases",
                        "c115_frozen_timing",
                        "c115_frozen_probe",
                        "c115_workspace_cases",
                        "c115_historical_projection",
                        "c115_workbench_grid",
                        "c115_workbench_assertions",
                        "c115_observation_cases",
                        "c115_content_cases",
                        "c115_atom_cases",
                        "c115_rebuild_cases",
                        "c115_workbench_receipts",
                    }:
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
        scan = subprocess.run(
            [
                "rg",
                "--json",
                "-F",
                "-e",
                COMPONENT.name,
                "-e",
                "anechoic-db-kernel-beta",
                "LAYER_4_ENGINE_STUDIO_C14",
                "--glob",
                "!**/DB_KERNEL_beta_C115/**",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertIn(scan.returncode, (0, 1), scan.stderr)
        self.assertEqual(
            _unapproved_references(_incoming_reference_lines(scan.stdout)), []
        )
        dockerfile = _C21 + "/docker/Dockerfile"
        unexpected = [
            (dockerfile, "RUN /usr/local/bin/anechoic-db-kernel-beta"),
            (
                _C21 + "/docker/image_runtime/runtime_images_common.py",
                "from FEATURE_PROGRAMMATIC.DB_KERNEL_beta_C115 import kernel",
            ),
        ]
        self.assertEqual(_unapproved_references(unexpected), unexpected)


if __name__ == "__main__":
    unittest.main()
