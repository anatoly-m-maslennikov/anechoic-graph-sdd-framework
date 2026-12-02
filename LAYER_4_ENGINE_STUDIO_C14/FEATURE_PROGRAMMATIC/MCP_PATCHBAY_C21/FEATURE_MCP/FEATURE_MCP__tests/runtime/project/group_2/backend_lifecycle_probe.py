"""Verify that a draft is visible through the shared backend."""

import asyncio


async def _assert_lifecycle_projection(test, client, root):
    created = await client.call_tool(
        "atom_lifecycle_create_update_atom",
        {
            "header": {
                "atom_family": "SPEC",
                "container": {"component": "C00"},
                "context": {"template": "axiom", "lens": "SPEC"},
                "tier": 0,
            },
            "content": "## Summary\n\nVerify Backend lifecycle.\n",
        },
    )
    payload = created.structured_content
    test.assertEqual("completed", payload["status"], payload)
    draft = payload["source"]
    test.assertTrue((root / draft["path"]).is_file())
    expected = [[draft["ref_id"]]]
    async with asyncio.timeout(20):
        while True:
            visible = await client.call_tool(
                "query_run",
                {
                    "sql": (
                        "SELECT exact_ref FROM native_references "
                        "WHERE exact_ref = '" + draft["ref_id"] + "'"
                    ),
                    "result_delivery": "inline",
                },
            )
            test.assertFalse(visible.is_error, visible.structured_content)
            if visible.structured_content["rows"] == expected:
                return
            await asyncio.sleep(0.1)
