import asyncio


class TicketCases:
    async def _create_ticket(self, client, template, container, summary):
        response = await client.call_tool(
            "atom_lifecycle_create_update_atom",
            {
                "header": {
                    "atom_family": "TKT",
                    "container": container,
                    "context": {"template": template},
                    "priority": 2,
                },
                "content": f"## Summary\n\n{summary}\n",
            },
        )
        result = response.structured_content
        self.assertEqual("completed", result["status"], result)
        return result["source"]

    def _write_ticket_queries(self):
        self._write(
            "001_TICKETS/TASKS/AN-T-011-EPIC--canonical.md",
            "AN-T-011",
            "active",
            1,
            label="Epic",
        )
        self._write(
            "001_TICKETS/TASKS/AN-T-012-SUB_EPIC--canonical.md",
            "AN-T-012",
            "active",
            1,
            label="Sub-epic",
        )
        self._write(
            "001_TICKETS/TASKS/AN-T-013-EPIC--legacy.md",
            "AN-T-013",
            "active",
            1,
            template="epic",
        )
        self._write(
            "001_TICKETS/TASKS/AN-T-014-TASK--custom.md",
            "AN-T-014",
            "active",
            1,
            label="Custom Group",
        )

    async def test_ticket_label_queries_and_legacy_epic_kind(self):
        self._write_ticket_queries()
        async with self._stdio_session() as client:
            await client.initialize()
            await self._check_ticket_queries(client)

    async def _check_ticket_queries(self, client):
        async def query(**arguments):
            response = await client.call_tool(
                "query_template",
                {
                    "template": "list_tickets",
                    "result_format": "json_matrix",
                    **arguments,
                },
            )
            self.assertFalse(response.is_error, response.structured_content)
            return response.structured_content

        epics = await query(kind="epic")
        self.assertEqual(
            ["ref", "summary", "kind", "status", "path", "label"],
            [column["name"] for column in epics["columns"]],
        )
        self.assertEqual(
            {
                ("AN-T-011", "task", "Epic"),
                ("AN-T-012", "task", "Sub-epic"),
                ("AN-T-013", "epic", None),
            },
            {(row[0], row[2], row[5]) for row in epics["rows"]},
        )
        self.assertEqual(
            ["AN-T-012"],
            [row[0] for row in (await query(label="sub epic"))["rows"]],
        )
        self.assertEqual(
            ["AN-T-014"],
            [row[0] for row in (await query(label="CUSTOM-GROUP"))["rows"]],
        )

    async def test_draft_epic_task_publishes_exact_container(self):
        root = self.root / "draft-epic-lifecycle"
        async with self._stdio_session(project_root=root) as client:
            await client.initialize()
            epic = await self._create_ticket(
                client, "epic", {"component": "C00"}, "Draft Epic"
            )
            child = await self._create_ticket(
                client, "task", {"atom": epic["atom_id"]}, "Draft Epic child"
            )
            self.assertEqual(
                (root / epic["path"]).with_suffix("") / "01_draft",
                (root / child["path"]).parent,
            )
            await self._assert_draft_epic_sql(client, epic, child)

    async def _assert_draft_epic_sql(self, client, epic, child):
        reference = child["ref_id"]
        async with asyncio.timeout(20):
            while True:
                result = await client.call_tool(
                    "query_run",
                    {
                        "sql": f"SELECT reference FROM atoms WHERE reference = '{reference}'",
                        "result_delivery": "inline",
                    },
                )
                self.assertFalse(result.is_error, result.structured_content)
                if result.structured_content["rows"] == [[reference]]:
                    break
                await asyncio.sleep(0.1)
        found = await client.call_tool(
            "query_run",
            {
                "sql": (
                    'SELECT "header.container.atom", "header.state.status", '
                    '"header.state.version" FROM atoms '
                    f"WHERE reference = '{reference}'"
                ),
                "result_delivery": "inline",
            },
        )
        self.assertFalse(found.is_error, found.structured_content)
        self.assertEqual(
            [[epic["atom_id"], "draft", child["version"]]],
            found.structured_content["rows"],
        )
