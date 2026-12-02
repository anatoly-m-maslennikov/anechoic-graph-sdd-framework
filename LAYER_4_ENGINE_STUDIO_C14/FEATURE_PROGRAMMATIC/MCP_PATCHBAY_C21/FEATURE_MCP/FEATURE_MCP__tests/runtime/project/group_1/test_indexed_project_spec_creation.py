"""Exercise indexed Draft creation against the real MCP Backend."""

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
from ....FEATURE_MCP__tests__shared import CONTROL, ROOT, project


def _archive_carrier(archive, number, status):
    atom_id = f"AN-S-{number}"
    header = {
        "atom_family": "SPEC",
        "atom_id": atom_id,
        "container": {"component": "C00"},
        "tier": 0,
        "context": {"lens": "SPEC", "template": "axiom"},
        "state": {
            "status": status,
            "version": 1,
            "updated_at": "2026-11-28T00:00:00Z",
        },
    }
    (archive / f"{atom_id}@1-SPEC-AXIOM--example.md").write_text(
        "---\n" + yaml.safe_dump(header) + "---\n\n## Summary\n\nExample\n"
    )


class IndexedProjectSpecCreationTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        selection = project(root)
        archive = root / CONTROL / "09_archived"
        archive.mkdir()
        _archive_carrier(archive, 90000, "archived")
        _archive_carrier(archive, 90001, "active")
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
        self.gateway = self.enterContext(native_runtime_gateway(selection))
        await self.gateway.initialize()
        self.addAsyncCleanup(self.gateway.close)

    async def call(self, name, arguments):
        response = await self.gateway.call(
            None, types.CallToolRequestParams(name=name, arguments=arguments)
        )
        self.assertFalse(response.is_error, response.structured_content)
        return response.structured_content

    async def test_create_and_read_back_with_invalid_archive_carrier(self):
        status = await self.call(
            "iwe_console_status", {"include_health": True}
        )
        self.assertIn("AN-S-90001", str(status))
        self.assertNotIn("AN-S-90000", str(status))
        result = await self.call(
            "atom_lifecycle_create_update_atom",
            {
                "header": {
                    "atom_family": "SPEC",
                    "container": {"component": "C00"},
                    "context": {"template": "axiom", "lens": "SPEC"},
                    "tier": 0,
                },
                "content": "\n## Summary\n\nExample\n",
            },
        )
        self.assertEqual("completed", result["status"], result)
        self.assertEqual("AN-S-90002@1-draft", result["source"]["ref_id"])
        expected = [["AN-S-90000@1"], ["AN-S-90002@1-draft"]]
        async with asyncio.timeout(20):
            while True:
                selected = await self.call(
                    "query_run",
                    {
                        "sql": "SELECT reference FROM atoms WHERE reference IN "
                        "('AN-S-90000@1', 'AN-S-90002@1-draft') ORDER BY reference",
                        "result_delivery": "inline",
                    },
                )
                if selected["rows"] == expected:
                    break
                await asyncio.sleep(0.1)
