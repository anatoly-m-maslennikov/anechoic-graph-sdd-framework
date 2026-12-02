"""Probe Project evidence through the candidate MCP endpoint."""

import asyncio
from hashlib import sha256
import os
import re
from pathlib import Path
from uuid import uuid4

from httpx2 import HTTPError
import yaml

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    native_carrier_path,
)


from ._canary_api import invoke_query, catalog_query_input


def _carrier_pattern(prefix):
    return rf"^{re.escape(prefix)}-[STPC]-[0-9]+[-@].*[.]md$"


def _staged_inventory(project, selection):
    control = project / selection["control_root"]
    prefix = selection["project_prefix"]
    pattern = re.compile(_carrier_pattern(prefix))
    paths = {
        f"./{path.name}"
        for path in project.iterdir()
        if path.is_file() and pattern.fullmatch(path.name)
    }
    for folder, directories, filenames in os.walk(control):
        if Path(folder) == control and "000_ANECHOIC_framework" in directories:
            directories.remove("000_ANECHOIC_framework")
        relative = Path(folder).relative_to(project).as_posix()
        paths.update(
            f"{relative}/{name}"
            for name in filenames
            if pattern.fullmatch(name)
        )
    return (
        prefix,
        len(paths),
        sha256("\n".join(sorted(paths)).encode()).hexdigest(),
    )


async def _inventory_matches(session, inventory):
    """Require exact coverage even when Current reports at most 50 issues."""
    if await _inventory_rows_match(session, inventory):
        return True
    status = await session.call_tool(
        "iwe_console_status", {"include_health": True}
    )
    paths = _known_issue_paths(status, inventory[0])
    return bool(paths) and await _inventory_rows_match(
        session, inventory, paths
    )


def _known_issue_paths(result, prefix):
    data = result.structured_content
    if result.is_error or not isinstance(data, dict):
        return ()
    pattern = re.compile(_carrier_pattern(prefix))
    return tuple(
        f"{path.parent.as_posix()}/{path.name}"
        for issue in data.get("ingestion_issues", ())
        if isinstance(issue, dict)
        and isinstance(issue.get("relative_path"), str)
        and pattern.fullmatch((path := Path(issue["relative_path"])).name)
    )


async def _inventory_rows_match(session, inventory, issue_paths=()):
    prefix, count, digest = inventory
    sources = (
        "atoms",
        "atom_parse_issues",
        "atom_schema_issues",
        "atom_physical_carrier_issues",
        "atom_declared_carrier_issues",
        "atom_duplicate_revision_issues",
    )
    carriers = " UNION ".join(
        f"SELECT relative_path, filename FROM {table}" for table in sources
    )
    pattern = _carrier_pattern(prefix).replace("'", "''")
    selected = (
        "SELECT relative_path || '/' || filename AS carrier "
        f"FROM ({carriers}) WHERE regexp_matches(filename, '{pattern}')"
    )
    if issue_paths:
        known = ", ".join(
            "('" + path.replace("'", "''") + "')" for path in issue_paths
        )
        selected += (
            f" UNION SELECT carrier FROM (VALUES {known}) AS issues(carrier)"
        )
    result = await session.call_tool(
        "query_run",
        {
            "sql": (
                f"WITH paths AS ({selected}) "
                "SELECT count(*), sha256(string_agg(carrier, chr(10) ORDER BY carrier)) "
                "FROM paths"
            ),
            "result_delivery": "inline",
            "result_format": "json_matrix",
        },
    )
    data = result.structured_content
    return (
        not result.is_error
        and isinstance(data, dict)
        and data.get("rows") == [[count, digest]]
    )


def _mcp_ready(
    port,
    timeout,
    *,
    query_enabled=True,
    manifest_ref=None,
    seed_ref=None,
    inventory=None,
):
    if not query_enabled or not manifest_ref or not seed_ref:
        return "failed"
    try:
        return asyncio.run(
            asyncio.wait_for(
                _query(
                    port,
                    timeout,
                    manifest_ref,
                    seed_ref,
                    inventory,
                ),
                timeout,
            )
        )
    except Exception:
        return "failed"


async def _query(port, timeout, manifest_ref, seed_ref, inventory):
    from httpx2 import AsyncClient
    from mcp.client.session import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    endpoint = f"http://127.0.0.1:{port}"
    async with AsyncClient(
        trust_env=False, follow_redirects=False, timeout=timeout
    ) as client:
        url = endpoint + "/anechoic/mcp"
        async with streamable_http_client(url, http_client=client) as streams:
            async with ClientSession(*streams) as session:
                await session.initialize()
                tools = await session.list_tools()
                if not {"query_run", "iwe_console_atom_document"} <= {
                    tool.name for tool in tools.tools
                }:
                    return "tools-unavailable"
                manifest = await session.call_tool(
                    "iwe_console_atom_document", {"ref_id": manifest_ref}
                )
                state = _archive_status(manifest, manifest_ref)
                if state != "ready":
                    return state
                state = await _revisions(
                    session, client, endpoint, manifest_ref, seed_ref
                )
                if state == "ready" and inventory is not None:
                    if not await _inventory_matches(session, inventory):
                        return "inventory-mismatch"
                return state


def _archive_status(result, manifest_ref):
    data = result.structured_content
    if result.is_error or not isinstance(data, dict):
        return "failed"
    if data.get("exact_ref") != manifest_ref or data.get("status") != "active":
        return "failed"
    if data.get("archive_pending") is True:
        return "pending"
    return "ready" if data.get("archive_pending") is False else "failed"


async def _revisions(session, client, endpoint, manifest_ref, seed_ref):
    atom_id, version = manifest_ref.split("@")
    references = [atom_id, seed_ref, seed_ref + "@3-draft", seed_ref + "@1"]
    expected = [
        [atom_id, int(version), "active"],
        [seed_ref, 2, "active"],
        [seed_ref + "@3-draft", 3, "draft"],
        [seed_ref + "@1", 1, "archived"],
    ]
    quoted = ", ".join(f"'{ref}'" for ref in references)
    arguments = {
        "sql": (
            'SELECT reference, "header.state.version", "header.state.status" '
            f"FROM atoms WHERE reference IN ({quoted})"
        ),
        "result_delivery": "inline",
        "result_format": "json_matrix",
    }
    result = await session.call_tool("query_run", arguments)
    if result.is_error or not _same_rows(result.structured_content, expected):
        return "failed"
    try:
        await catalog_query_input(client, endpoint)
        response = await invoke_query(client, endpoint, arguments)
        response.raise_for_status()
        data = response.json()
        project = data["project"]
        if (
            re.fullmatch(r"[0-9a-f]{64}", project["instance_id"])
            and project["prefix"] == atom_id.split("-", 1)[0]
            and _same_rows(data["result"]["value"], expected)
        ):
            return "ready"
    except TypeError, ValueError, KeyError, HTTPError:
        pass
    return "api-evidence-failed"


def _same_rows(data, expected):
    return (
        isinstance(data, dict)
        and isinstance(data.get("rows"), list)
        and len(data["rows"]) == len(expected)
        and all(row in data["rows"] for row in expected)
    )


def _seed_canary(control: Path, prefix: str) -> str:
    identity = f"{prefix}-S-{uuid4().int % 10**16 + 10**16}"
    rows = (("active", 2), ("draft", 3), ("archived", 1))
    for status, version in rows:
        header = {
            "atom_family": "SPEC",
            "atom_id": identity,
            "tier": 0,
            "container": {"component": "C00"},
            "context": {"template": "axiom", "lens": "SPEC"},
            "state": {
                "status": status,
                "version": version,
                "updated_at": "2026-11-19T00:00:00Z",
            },
        }
        summary = f"Packaged smoke {identity}"
        path = native_carrier_path(
            header, summary, project_root=control, owner_directory=control
        )
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as stream:
            stream.write(
                f"---\n{yaml.safe_dump(header, sort_keys=False)}---\n\n## Summary\n\n{summary}\n"
            )
    return identity
