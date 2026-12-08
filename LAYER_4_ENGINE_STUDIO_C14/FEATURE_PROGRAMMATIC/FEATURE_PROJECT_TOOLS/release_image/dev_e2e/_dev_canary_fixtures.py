"""Seed editable Drafts in the disposable Project before MCP starts."""

from datetime import datetime, timezone
from uuid import uuid4

import yaml

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    native_carrier_path,
)

RELATION = "IS_REPLACEMENT_FOR"


def seed_editable_drafts(project, selection):
    control = project / selection["control_root"]
    reference = selection["manifest_ref"].partition("@")[0]
    number = uuid4().int % 10**16 + 10**16
    cases = []
    for family, marker, template in (
        ("SPEC", "S", "axiom"),
        ("TKT", "T", "task"),
    ):
        atom_id = f"{selection['project_prefix']}-{marker}-{number}"
        summary = f"Dev E2E Canary {family} editable Draft"
        body = f"\n## Summary\n\n{summary}\n"
        header = {
            "atom_family": family,
            "atom_id": atom_id,
            "container": {"component": "C00"},
            "context": {"template": template},
            "state": {
                "status": "draft",
                "version": 1,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            },
            "relations": {RELATION: [reference]},
        }
        if family == "SPEC":
            header["tier"] = 0
            header["context"]["viewpoint"] = "SPEC"
        else:
            header["priority"] = 2
            header["context"]["label"] = "Task"
        path = native_carrier_path(
            header, summary, project_root=control, owner_directory=control
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as stream:
            stream.write(
                "---\n"
                + yaml.safe_dump(header, sort_keys=False)
                + "---\n"
                + body
            )
        cases.append((family, f"{atom_id}@1-draft", body, reference))
    return cases
