"""Shared Project workspace isolation assertions."""

import asyncio


class WorkspaceIsolationCases:
    async def _assert_workspaces_open(self, session):
        self.assertFalse(
            (
                self.projects_by_name["alpha"]
                / ".anechoic_runtime/db/project.duckdb"
            ).exists()
        )
        self.assertTrue(
            (
                self.projects_by_name["beta"]
                / ".anechoic_runtime/db/project.duckdb"
            ).is_file()
        )
        responses = await asyncio.gather(
            *(
                session.call_tool(
                    "workspace_open",
                    {
                        "session_id": "same-id",
                        "project_root": str(self.projects_by_name[name]),
                    },
                )
                for name in ("alpha", "beta")
            )
        )
        self.assertTrue(
            all(not response.is_error for response in responses), responses
        )
        self.assertEqual(
            ["alpha", "beta"],
            [r.structured_content["project_name"] for r in responses],
        )
        for root in self.projects_by_name.values():
            workspaces = root / ".anechoic_runtime/iwe_console/workspaces"
            self.assertEqual(1, len(list(workspaces.glob("*.json"))))

    async def _assert_views_isolated(self, session):
        created = await session.call_tool(
            "view_create",
            {
                "project_root": str(self.projects_by_name["alpha"]),
                "workspace_id": "same-id",
            },
        )
        self.assertFalse(created.is_error, created.structured_content)
        states = await asyncio.gather(
            *(
                session.call_tool(
                    "workspace_get",
                    {
                        "workspace_id": "same-id",
                        "project_root": str(self.projects_by_name[name]),
                    },
                )
                for name in ("alpha", "beta")
            )
        )
        self.assertEqual(
            [2, 1], [len(r.structured_content["views"]) for r in states]
        )

    async def _assert_missing_and_outside_roots(self, session):
        common = {}
        missing = await session.call_tool("query_schema", common)
        outside = await session.call_tool(
            "query_schema",
            {**common, "project_root": str(self.root)},
        )
        self.assertTrue(missing.is_error)
        self.assertTrue(outside.is_error)
        self.assertIn("project_root", str(missing.structured_content).lower())
        self.assertIn("outside", str(outside.structured_content).lower())
