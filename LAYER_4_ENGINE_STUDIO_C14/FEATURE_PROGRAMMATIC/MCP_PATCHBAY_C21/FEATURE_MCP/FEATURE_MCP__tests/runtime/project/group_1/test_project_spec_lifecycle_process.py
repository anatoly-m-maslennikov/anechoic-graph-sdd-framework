"""Project SPEC lifecycle against the real MCP Backend and active Model."""

import asyncio
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from mcp import types
import yaml

from FEATURE_PROGRAMMATIC.MCP_PATCHBAY_C21.FEATURE_MCP.gateway.gateway__shared import (
    native_runtime_gateway,
)
from ....FEATURE_MCP__tests__shared import CONTROL
from ....FEATURE_MCP__tests__shared import ROOT
from ....FEATURE_MCP__tests__shared import project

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
