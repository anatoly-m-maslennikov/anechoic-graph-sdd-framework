"""Exercise native startup with an untouched legacy archive."""

import hashlib
import json
import os
from pathlib import Path
from shutil import copytree
import tempfile
import unittest
from unittest.mock import patch

import httpx2
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamable_http_client
import yaml

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.FEATURE_MCP__shared import (  # noqa: E402
    select_runtime_project as startup_selection,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.transport_support.paths.paths__shared import (
    MCP_PATH,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.FEATURE_MCP__shared import (
    ProjectBinding,
)
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.gateway__shared import (
    create_http_app as create_app,
)
from FEATURE_PROGRAMMATIC.test_support.test_support__shared import (
    extension_directory,
)  # noqa: E402
from ....FEATURE_MCP__tests__shared import project as native_project
from ..group_1 import test_native_startup as fixture


MCP = Path(__file__).resolve().parents[4]
PROGRAMMATIC = MCP.parents[1] / "FEATURE_PROGRAMMATIC"


class NativeProductionStartupTests(unittest.IsolatedAsyncioTestCase):
    def _add_analysis_asset(self):
        self.asset = self.root / (
            ".anechoic_anechoic/__TICKETS/ASSETS/AN-T-009-ANALYSIS_REPORT--verify."
            "md"
        )
        self.asset.parent.mkdir(parents=True)
        header = {
            "atom_family": "TKT",
            "atom_id": "AN-T-009",
            "priority": 2,
            "container": {"component": "C00"},
            "context": {"template": "analysis_report"},
            "state": {
                "version": 2,
                "status": "active",
                "updated_at": "2026-11-19T00:00:00Z",
            },
        }
        self.asset.write_text(
            f"---\n{yaml.safe_dump(header)}---\n\n## Summary\n\nFixture.\n",
            encoding="utf-8",
        )

    def setUp(self):
        self.root = Path(
            self.enterContext(tempfile.TemporaryDirectory())
        ).resolve()
        legacy = fixture.RuntimeSelectionTests.legacy(
            self, ".anechoic_legacy", declared=".anechoic_anechoic"
        )
        fixture.RuntimeSelectionTests.manifest(
            self, self.root / ".anechoic_anechoic", component="C00"
        )
        self._add_analysis_asset()
        self.typed_draft = self.asset.parent / (
            "01_draft/AN-T-012@2-draft-ANALYSIS_REPORT--verify.md"
        )
        self.typed_draft.parent.mkdir()
        self.typed_draft.write_text(
            self.asset.read_text()
            .replace("AN-T-009", "AN-T-012")
            .replace("status: active", "status: draft")
        )
        self._add_untyped_asset()
        self.archived_asset = self.asset.parent / (
            "09_archived/AN-T-011@2-ANALYSIS_REPORT--verify.md"
        )
        self.archived_asset.parent.mkdir()
        self.archived_asset.write_text(
            self.asset.read_text(encoding="utf-8")
            .replace("AN-T-009", "AN-T-011")
            .replace("status: active", "status: archived")
            .replace("status: active", "status: archived"),
            encoding="utf-8",
        )
        self.old_path = (
            ".anechoic_legacy/02_analysis_and_advisory/CA-P-9--old-asset.md"
        )
        old = self.root / self.old_path
        old.parent.mkdir(parents=True)
        old.write_text("Retained legacy source.\n", encoding="utf-8")
        self.alias_path = (
            self.root / ".anechoic_anechoic/_migration/native-aliases.json"
        )
        self.alias_path.parent.mkdir(parents=True)
        self.alias_path.write_text(
            json.dumps([["CA-P-9@2", self.old_path, "AN-T-009@2"]]),
            encoding="utf-8",
        )
        (self.root / "native-aliases.json").write_text(
            self.alias_path.read_text(encoding="utf-8"), encoding="utf-8"
        )
        self.legacy = legacy

    def _add_untyped_asset(self):
        self.untyped_asset = (
            self.root
            / ".anechoic_anechoic/001_TICKETS/ASSETS/01_draft"
            / "AN-T-010@1-draft-ASSET--legacy.md"
        )
        self.untyped_asset.parent.mkdir(parents=True)
        header = {
            "identity": {"atom_id": "AN-T-010"},
            "context": {"container": {"component": "C00"}},
            "state": {
                "version": 1,
                "status": "draft",
                "updated_at": "2026-11-19T00:00:00Z",
            },
        }
        self.untyped_asset.write_text(
            f"---\n{yaml.safe_dump(header)}---\n\n## Summary\n\nFixture.\n",
            encoding="utf-8",
        )

    def legacy_digests(self):
        return {
            p.relative_to(self.legacy): hashlib.sha256(
                p.read_bytes()
            ).hexdigest()
            for p in self.legacy.rglob("*")
            if p.is_file()
        }

    async def _assert_native_catalog(self, client):
        await client.initialize()
        tools = {tool.name for tool in (await client.list_tools()).tools}
        self.assertTrue(
            {
                "query_run",
                "atom_lifecycle_create_update_atom",
                "atom_lifecycle_change_atom_status",
            }
            <= tools
        )
        schema = await client.call_tool("query_schema", {})
        self.assertNotIn(
            "native_legacy_references",
            schema.structured_content["tables"],
        )
        self.assertNotIn(
            "native_migration_paths",
            schema.structured_content["tables"],
        )

    async def _assert_native_update(self, client):
        updated = await client.call_tool(
            "atom_lifecycle_create_update_atom",
            {
                "atom_id": "AN-T-009@2",
                "edit": True,
                "content": (
                    "## Summary\n\nFixture.\n\n## Work\n\nUpdated "
                    "through MCP.\n"
                ),
            },
        )
        await self._assert_untyped_asset_is_immutable(client)
        self.assertFalse(updated.is_error, updated)
        self.assertEqual("completed", updated.structured_content["status"])
        visible = await client.call_tool(
            "query_run",
            {
                "sql": (
                    "SELECT exact_ref FROM native_references "
                    "WHERE stable_ref = 'AN-T-009'"
                ),
                "result_delivery": "inline",
            },
        )
        self.assertFalse(visible.is_error, visible.structured_content)
        self.assertEqual(
            [["AN-T-009@2"]],
            visible.structured_content["rows"],
        )
        self.assertIn(
            "Updated through MCP.",
            self.asset.read_text(encoding="utf-8"),
        )

    async def test_production_http_uses_native_model_without_alias_map(self):
        with tempfile.TemporaryDirectory() as directory:
            prepared = native_project(Path(directory).resolve())
            control = self.root / ".anechoic_anechoic"
            (control / "AN-S-001-PROJECT_MANIFEST--declare.md").unlink()
            (self.root / prepared.manifest_path.name).write_text(
                prepared.manifest_path.read_text().replace(
                    "'prefix': 'underscore'", "'prefix': 'dot'"
                )
            )
            copytree(prepared.control_root, control, dirs_exist_ok=True)
        self.alias_path.unlink()
        before = self.legacy_digests()
        selection = startup_selection(self.root)
        self.assertIsInstance(selection, ProjectBinding)
        self.assertEqual(
            (prepared.manifest_ref, self.root / ".anechoic_anechoic"),
            (selection.manifest_ref, selection.control_root),
        )
        cache = extension_directory(MCP.parents[2])

        with patch.dict(
            os.environ,
            {
                "ANECHOIC_RUNTIME_NAMESPACE": "docker",
                "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY": str(cache),
            },
        ):
            app = create_app(self.root, selection=selection)
            async with app.starlette_app.router.lifespan_context(
                app.starlette_app
            ):
                async with httpx2.AsyncClient(
                    transport=httpx2.ASGITransport(app=app),
                    base_url="http://127.0.0.1:18093",
                ) as http:
                    async with (
                        streamable_http_client(
                            "http://127.0.0.1:18093" + MCP_PATH,
                            http_client=http,
                        ) as streams,
                        ClientSession(*streams) as client,
                    ):
                        await self._assert_native_catalog(client)
                        await self._assert_native_update(client)
                        await self._assert_typed_draft_asset_edit(client)
                        await self._assert_archived_asset_is_immutable(client)
        self.assertEqual(before, self.legacy_digests())

    async def _assert_typed_draft_asset_edit(self, client):
        reference = "AN-T-012@2-draft"
        content = "## Summary\n\nFixture.\n\n## Work\n\nUpdated Draft Asset.\n"
        updated = await client.call_tool(
            "atom_lifecycle_create_update_atom",
            {"atom_id": reference, "edit": True, "content": content},
        )
        self.assertFalse(updated.is_error, updated)
        source = updated.structured_content["source"]
        self.assertEqual(
            (reference, "draft", 2),
            (source["ref_id"], source["status"], source["version"]),
        )
        self.assertIn(
            "Updated Draft Asset.", (self.root / source["path"]).read_text()
        )

    async def _assert_untyped_asset_is_immutable(self, client):
        before = self.untyped_asset.read_bytes()
        updated = await client.call_tool(
            "atom_lifecycle_create_update_atom",
            {
                "atom_id": "AN-T-010@1-draft",
                "edit": True,
                "content": (
                    "## Summary\n\nFixture.\n\n## Work\n\nUpdated through "
                    "MCP.\n"
                ),
            },
        )
        self.assertTrue(updated.is_error, updated)
        self.assertEqual(before, self.untyped_asset.read_bytes())

    async def _assert_archived_asset_is_immutable(self, client):
        before = self.archived_asset.read_bytes()
        reply = await client.call_tool(
            "atom_lifecycle_create_update_atom",
            {
                "atom_id": "AN-T-011@2",
                "edit": True,
                "content": "## Summary\n\nFixture.\n\nEdit.\n",
            },
        )
        self.assertTrue(reply.is_error, reply.structured_content)
        self.assertNotIn("source", reply.structured_content)
        self.assertEqual(before, self.archived_asset.read_bytes())

    def test_bad_migration_map_is_outside_startup_inputs(self):
        self.alias_path.write_text("{")
        before = self.legacy_digests()
        selection = startup_selection(self.root)
        self.assertIsInstance(
            create_app(self.root, selection=selection).gateway.selection,
            ProjectBinding,
        )
        self.assertEqual(before, self.legacy_digests())

    def test_http_entrypoint_uses_production_selection(self):
        from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.gateway__shared import (
            main as http_main,
        )

        with patch("os.execv") as launch:
            self.assertIsNone(http_main(["--project-root", str(self.root)]))
        launch.assert_called_once()
        self.assertEqual(
            [
                "FEATURE_PROGRAMMATIC.STUDIO_INGRESS_C117.shared_runtime",
                "--project-root",
                str(self.root),
                "--transport",
                "streamable-http",
            ],
            launch.call_args.args[1][4:],
        )


if __name__ == "__main__":
    unittest.main()
