"""Project SPEC lifecycle against the real MCP Backend and active Model."""

import asyncio
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml
from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.gateway__shared import (
    native_runtime_gateway,
)
from mcp import types

from ....FEATURE_MCP__tests__shared import CONTROL, ROOT, project

BODY = "\n## Summary\n\nExample\n\n## Guarantee\n\nThe output is available.\n"


class ProjectSpecLifecycleProcessTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.root = Path(
            self.enterContext(tempfile.TemporaryDirectory())
        ).resolve()
        self.enterContext(
            patch.dict(
                os.environ,
                {
                    "ANECHOIC_RUNTIME_NAMESPACE": "docker",
                    "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY": str(
                        ROOT / ".anechoic_tmp/workbench/extensions"
                    ),
                },
            )
        )
        self.gateway = self.enterContext(
            native_runtime_gateway(project(self.root))
        )
        await self.gateway.initialize()
        self.addAsyncCleanup(self.gateway.close)

    async def call(self, name, arguments, *, refused=False):
        response = await self.gateway.call(
            None,
            types.CallToolRequestParams(
                name="atom_lifecycle_" + name, arguments=arguments
            ),
        )
        value = response.structured_content
        self.assertEqual(refused, response.is_error, value)
        if refused:
            self.assertFalse(value.get("source"))
            self.assertFalse(value.get("effects"))
            self.assertFalse(value.get("publication"))
        else:
            self.assertEqual("completed", value["status"], value)
        return value

    async def draft(
        self,
        template,
        *,
        body="\n## Summary\n\nExample\n",
        tier=0,
        container=None,
        refused=False,
    ):
        return await self.call(
            "create_update_atom",
            {
                "header": {
                    "atom_family": "SPEC",
                    "container": container or {"component": "C00"},
                    "context": {"template": template, "lens": "SPEC"},
                    "tier": tier,
                },
                "content": body,
            },
            refused=refused,
        )

    async def change(self, ref, status, *, refused=False):
        reply = await self.call(
            "change_atom_status",
            {"atom_id": ref, "target_status": status},
            refused=refused,
        )
        return reply if refused else reply["source"]["saved"]

    async def test_draft_epic_child_and_workbench_sql(self):
        async def create(label, container, summary):
            result = await self.call(
                "create_update_atom",
                {
                    "header": {
                        "atom_family": "TKT",
                        "container": container,
                        "context": {"template": "task", "label": label},
                        "priority": 2,
                    },
                    "content": f"## Summary\n\n{summary}\n",
                },
            )
            return result["source"]

        epic = await create("Epic", {"component": "C00"}, "Draft parent")
        child = await create("Task", {"atom": epic["atom_id"]}, "Draft child")
        self.assertIn("-draft", epic["ref_id"])
        await self.change(epic["ref_id"], "in_queue")
        expected = {epic["atom_id"], child["atom_id"]}
        sql = (
            "SELECT reference FROM atoms WHERE reference IN "
            + "("
            + ", ".join(f"'{ref}'" for ref in sorted(expected))
            + ") ORDER BY reference"
        )
        for _ in range(100):
            result = await self.gateway.call(
                None,
                types.CallToolRequestParams(
                    name="query_run",
                    arguments={"sql": sql, "result_delivery": "inline"},
                ),
            )
            if (
                not result.is_error
                and len(result.structured_content.get("rows", [])) == 2
            ):
                break
            await asyncio.sleep(0.1)
        self.assertFalse(result.is_error, result.structured_content)
        self.assertEqual(
            expected, {row[0] for row in result.structured_content["rows"]}
        )

    async def test_project_spec_lifecycle(self):
        for check in (
            self._check_axiom,
            self._check_applicable_principle,
            self._check_project_contract,
            self._check_inline_admitted_model,
        ):
            with self.subTest(check=check.__name__):
                await check()

    async def _check_inline_admitted_model(self):
        (descriptor,) = (self.root / ".anechoic_tmp/manifest_runtime").glob(
            "generation-*/model.json"
        )
        original = descriptor.read_bytes()
        try:
            descriptor.write_bytes(original + b"\n")
            after = await self.draft("axiom")
            self.assertTrue(after["publication"]["input_generation"])
        finally:
            descriptor.write_bytes(original)

    async def _check_axiom_graph(self):
        graph = await self.gateway.call(
            None,
            types.CallToolRequestParams(
                name="query_run",
                arguments={
                    "sql": "SELECT source_ref, target_ref, relation_type, "
                    "derived FROM relations WHERE (source_ref, target_ref) "
                    "IN (('AN-S-3037', 'C00'), ('C00', 'AN-S-3037')) "
                    "AND relation_type IN ('IS_CONTAINED_BY', 'CONTAINS') "
                    "ORDER BY derived",
                    "result_delivery": "inline",
                },
            ),
        )
        self.assertFalse(graph.is_error, graph.structured_content)
        self.assertEqual(
            [
                ["AN-S-3037", "C00", "IS_CONTAINED_BY", False],
                ["C00", "AN-S-3037", "CONTAINS", True],
            ],
            graph.structured_content["rows"],
        )

    async def _check_axiom(self):
        await self.draft("axiom", tier=-1, refused=True)
        await self.draft("axiom", body="\n## Claim\n\nExample\n", refused=True)
        await self.draft(
            "axiom",
            refused=True,
            body="\n## Summary\n\nExample\n\n## Summary\n\nDuplicate\n",
        )
        await self._check_axiom_graph()
        draft = (await self.draft("axiom"))["source"]
        ready = await self.change(draft["ref_id"], "ready")
        active = await self.change(ready["ref_id"], "active")
        path = self.root / active["path"]
        self.assertEqual(
            0, yaml.safe_load(path.read_text().split("---", 2)[1])["tier"]
        )
        self.assertEqual(self.root / CONTROL, path.parent)

    async def _check_applicable_principle(self):
        for tier in (1, 2):
            with self.subTest(tier=tier):
                draft = (await self.draft("applicable_principle", tier=tier))[
                    "source"
                ]
                header = yaml.safe_load(
                    (self.root / draft["path"]).read_text().split("---", 2)[1]
                )
                self.assertEqual(tier, header["tier"])
        for tier in (0, 3):
            with self.subTest(tier=tier):
                await self.draft(
                    "applicable_principle", tier=tier, refused=True
                )

    async def _check_project_contract(self):
        for body in (
            "\n## Summary\n\nExample\n",
            BODY.replace("The output is available.", "   "),
            BODY + "\n## Guarantee\n\nDuplicate\n",
        ):
            with self.subTest(body=body):
                await self.draft("project_contract", body=body, refused=True)
        await self.draft("project_contract", body=BODY, tier=1, refused=True)
        await self.draft(
            "project_contract",
            body=BODY,
            container={"component": "C9"},
            refused=True,
        )
        draft = (await self.draft("project_contract", body=BODY))["source"]
        await self.check_invalid_then_restore(draft, "ready")
        ready = await self.change(draft["ref_id"], "ready")
        await self.check_invalid_then_restore(ready, "active")
        active = await self.change(ready["ref_id"], "active")
        self.assertEqual("active", active["status"])

    async def check_invalid_then_restore(self, artifact, status):
        path = self.root / artifact["path"]
        original = path.read_text()
        invalid = original.replace("\nExample\n", "\nExample.\n").replace(
            "The output is available.", " "
        )
        path.write_text(invalid)
        ref = artifact["ref_id"]
        try:
            await self.wait_for_summary(ref, "Example.")
            await self.change(ref, status, refused=True)
            self.assertEqual(invalid, path.read_text())
        finally:
            path.write_text(original)
        await self.wait_for_summary(ref, "Example")

    async def wait_for_summary(self, ref, summary):
        async with asyncio.timeout(15):
            while True:
                result = await self.gateway.call(
                    None,
                    types.CallToolRequestParams(
                        name="query_run",
                        arguments={
                            "sql": (
                                'SELECT "content.summary" FROM atoms WHERE '
                                "reference = '"
                                f"{ref}"
                                "' "
                            ),
                            "result_delivery": "inline",
                        },
                    ),
                )
                self.assertFalse(result.is_error, result.structured_content)
                if result.structured_content["rows"] == [[summary]]:
                    return
                await asyncio.sleep(0.1)


class DirectStdioLifecycleTests(unittest.IsolatedAsyncioTestCase):
    async def test_draft_epic_child_sql(self):
        import sys

        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        project(root)
        params = StdioServerParameters(
            command=sys.executable,
            args=[
                "-B",
                "-P",
                "-m",
                "FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.server",
                "--project-root",
                str(root),
                "--control-root",
                CONTROL,
            ],
            env={
                **os.environ,
                "PYTHONPATH": str(ROOT / "LAYER_4_ENGINE_STUDIO_C14"),
                "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY": str(
                    ROOT / ".anechoic_tmp/workbench/extensions"
                ),
            },
        )
        async with (
            asyncio.timeout(90),
            stdio_client(params) as streams,
            ClientSession(*streams) as client,
        ):
            await client.initialize()
            names = {tool.name for tool in (await client.list_tools()).tools}
            self.assertTrue(
                {
                    "atom_lifecycle_create_update_atom",
                    "atom_lifecycle_change_atom_status",
                }
                <= names
            )
            self.assertFalse(
                {
                    "atom_lifecycle_create_draft",
                    "atom_lifecycle_update",
                    "atom_lifecycle_archive",
                    "atom_lifecycle_promote_draft",
                    "atom_lifecycle_change_status",
                    "atom_lifecycle_create_asset",
                    "atom_lifecycle_direct_update",
                }
                & names
            )

            async def create(label, container):
                result = await client.call_tool(
                    "atom_lifecycle_create_update_atom",
                    {
                        "header": {
                            "atom_family": "TKT",
                            "container": container,
                            "context": {"template": "task", "label": label},
                            "priority": 2,
                        },
                        "content": f"## Summary\n\nDisposable {label}\n",
                    },
                )
                self.assertFalse(result.is_error, result.structured_content)
                return result.structured_content["source"]

            epic = await create("Epic", {"component": "C00"})
            child = await create("Task", {"atom": epic["atom_id"]})
            reference = child["ref_id"]
            self.assertEqual(
                (root / epic["path"]).with_suffix("") / "01_draft",
                (root / child["path"]).parent,
            )
            async with asyncio.timeout(25):
                while True:
                    result = await client.call_tool(
                        "query_run",
                        {
                            "sql": f"SELECT reference FROM atoms WHERE reference = '{reference}'",
                            "result_delivery": "inline",
                        },
                    )
                    self.assertFalse(
                        result.is_error, result.structured_content
                    )
                    if result.structured_content["rows"] == [[reference]]:
                        break
                    await asyncio.sleep(0.1)
