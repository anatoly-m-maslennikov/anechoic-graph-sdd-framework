"""Lifecycle latency scenarios shared with the image test."""

SUMMARY = "## Summary\n\nMeasure lifecycle latency.\n"
AXIOM = SUMMARY + "\n## Claim\n\n### Prose Claim\n\nReturn a result.\n"


def target(ref, version=1):
    return {"ref_id": ref, "version": version}


class LatencyScenarios:
    async def _task(self, client, samples):
        draft = await self._run(
            client,
            samples,
            "Create Task Draft",
            "create_draft",
            {
                "newAtom": {
                    "template": "task",
                    "container": {"component": "C00"},
                    "body": SUMMARY,
                }
            },
            "draft",
        )
        atom = draft.split("@")[0]
        await self._run(
            client,
            samples,
            "Publish Task Draft",
            "promote_draft",
            {
                "target": target(draft),
                "targetStatus": "backlog",
            },
            "backlog",
            f"{atom}@1",
        )
        await self._run(
            client,
            samples,
            "Queue Task",
            "change_status",
            {
                "target": target(atom),
                "targetStatus": "in_queue",
            },
            "in_queue",
            f"{atom}@1",
        )
        await self._revise_task(client, samples, atom)

    async def _revise_task(self, client, samples, atom):
        revised = await self._run(
            client,
            samples,
            "Revise Task",
            "update",
            {
                "sourceCurrent": target(atom),
                "changes": {"body": SUMMARY + "\nRevised.\n"},
            },
            "draft",
            f"{atom}@2-draft",
        )
        await self._run(
            client,
            samples,
            "Publish Task revision",
            "promote_draft",
            {
                "target": target(revised, 2),
                "targetStatus": "backlog",
            },
            "backlog",
            f"{atom}@2",
        )

    async def _asset(self, client, samples):
        asset = await self._run(
            client,
            samples,
            "Create Ticket Asset",
            "create_asset",
            {
                "newAtom": {
                    "template": "work_report",
                    "body": SUMMARY,
                }
            },
            "in_queue",
        )
        await self._run(
            client,
            samples,
            "Update Asset body",
            "direct_update",
            {
                "target": target(asset.split("@")[0]),
                "changes": {"body": SUMMARY + "\nResult.\n"},
            },
            "in_queue",
            asset,
        )

    async def _axiom(self, client, samples):
        draft = await self._run(
            client,
            samples,
            "Create Axiom Draft",
            "create_draft",
            {
                "newAtom": {
                    "template": "axiom",
                    "container": {"component": "C00"},
                    "lens": "SPEC",
                    "body": AXIOM,
                }
            },
            "draft",
        )
        atom = draft.split("@")[0]
        await self._run(
            client,
            samples,
            "Publish Axiom Draft",
            "promote_draft",
            {
                "target": target(draft),
                "targetStatus": "ready",
            },
            "ready",
            f"{atom}@1",
        )
        await self._run(
            client,
            samples,
            "Activate Axiom",
            "change_status",
            {
                "target": target(atom),
                "targetStatus": "active",
            },
            "active",
            f"{atom}@1",
        )
        await self._revise_axiom(client, samples, atom)

    async def _revise_axiom(self, client, samples, atom):
        revised = await self._run(
            client,
            samples,
            "Revise Axiom",
            "update",
            {
                "sourceCurrent": target(atom),
                "changes": {"body": AXIOM + "\nRevised.\n"},
            },
            "draft",
            f"{atom}@2-draft",
        )
        await self._run(
            client,
            samples,
            "Archive Axiom Draft",
            "archive",
            {
                "target": target(revised, 2),
            },
            "archived",
            f"{atom}@2",
        )
        await self._run(
            client,
            samples,
            "Archive Active Axiom",
            "archive",
            {
                "target": target(atom),
            },
            "archived",
            f"{atom}@1",
        )
