"""Qualify two Projects through the real shared Studio listener."""

import asyncio
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from httpx2 import AsyncClient
from runtime_settings_CS7.runtime_settings_CS7__public import DEFAULT_TIMEOUTS

from ._canary_api import invoke_query, catalog_query_input
from .dev_e2e.dev_e2e__shared import host_canary

_ASSETS = Path(__file__).with_name("shared_project")
_ONTOLOGY = "LAYER_1_META_ONTOLOGY_C9"
_TIMEOUT = DEFAULT_TIMEOUTS.work_seconds
_SQL = "SELECT reference FROM atoms WHERE reference LIKE 'EX-T-%' ORDER BY reference"


def _task(folder, number):
    path = folder / f"EX-T-{number}-TASK--example.md"
    with path.open("x", encoding="utf-8") as stream:
        stream.write(
            (_ASSETS / "task.md.in").read_text().format(number=number)
        )
    return path


def _stage(source, root, number):
    control = root / "_anechoic_example"
    tasks = control / "001_TICKETS/TASKS"
    tasks.mkdir(parents=True)
    shutil.copyfile(
        _ASSETS / "manifest.md.in",
        control / "EX-S-1-PROJECT_MANIFEST--declare-example.md",
    )
    # Use the candidate ontology with the fixture's Project prefix.
    ontology = control / _ONTOLOGY
    shutil.copytree(source / _ONTOLOGY, ontology)
    for carrier in sorted(ontology.rglob("*.md")):
        carrier.write_text(carrier.read_text().replace("AN-S-", "EX-S-"))
        if carrier.name.startswith("AN-S-"):
            carrier.rename(carrier.with_name("EX-S-" + carrier.name[5:]))
    _task(tasks, number)
    return tasks


def _require(condition, message):
    if not condition:
        raise ValueError(f"Shared Studio canary: {message}")


def _query(root, **overrides):
    return {
        "project_root": str(root),
        "sql": _SQL,
        "result_delivery": "inline",
        "result_format": "json_matrix",
    } | overrides


async def _rows(session, client, endpoint, roots, expected):
    async def mcp(root, rows):
        reply = await session.call_tool("query_run", _query(root))
        _require(
            not reply.is_error,
            f"MCP query failed for {root.name}: {reply.structured_content}",
        )
        return reply.structured_content["rows"] == rows

    async with asyncio.timeout(_TIMEOUT):
        while True:
            if all(
                await asyncio.gather(
                    *(
                        mcp(root, rows)
                        for root, rows in zip(roots, expected, strict=True)
                    )
                )
            ):
                break
            await asyncio.sleep(0.25)

    instances = []
    for root, rows in zip(roots, expected, strict=True):
        reply = await invoke_query(client, endpoint, _query(root))
        reply.raise_for_status()
        value = reply.json()
        _require(
            value["result"]["value"]["rows"] == rows,
            f"REST rows differ for {root.name}",
        )
        instances.append(value["project"]["instance_id"])
    _require(
        len(set(instances)) == len(roots),
        "REST selected the same Project instance twice",
    )
    return instances


async def _exercise(endpoint, roots, folders, log):
    from ._canary_restart import require_watcher
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    async with (
        AsyncClient(trust_env=False, timeout=_TIMEOUT) as client,
        streamable_http_client(
            endpoint + "/anechoic/mcp", http_client=client
        ) as streams,
        ClientSession(*streams) as session,
    ):
        await session.initialize()
        tools = {
            tool.name: tool.input_schema
            for tool in (await session.list_tools()).tools
        }
        schemas = (
            tools["query_run"],
            await catalog_query_input(client, endpoint),
        )
        _require(
            all("project_root" in schema["required"] for schema in schemas),
            "shared catalogs must require Project selection",
        )
        baseline = ([["EX-T-11"]], [["EX-T-22"]])
        instances = await _rows(session, client, endpoint, roots, baseline)
        outside = roots[0].parent.parent
        refusal = await session.call_tool("query_run", _query(outside))
        _require(
            refusal.is_error
            and "outside_project_root" in json.dumps(refusal.model_dump()),
            "MCP accepted or misclassified the outside Project",
        )
        refused = await invoke_query(client, endpoint, _query(outside))
        _require(
            refused.json()["error"]["code"] == "outside_project_root",
            "REST accepted or misclassified the outside Project",
        )
        invalid = await invoke_query(client, endpoint, _query(roots[0], sql=1))
        _require(
            "error" in invalid.json(), "REST accepted an invalid SQL type"
        )
        mismatched = await invoke_query(
            client, endpoint, _query(roots[1]), instance=instances[0]
        )
        _require(
            "error" in mismatched.json(),
            "REST accepted a mismatched Project instance",
        )
        # Observe both watcher publications before asking either interface
        # to read back the changes.
        offset = log.stat().st_size
        created = [
            _task(folder, number)
            for folder, number in zip(folders, (33, 44), strict=True)
        ]
        await _wait_for_publications(log, offset, "insert")
        changed = ([["EX-T-11"], ["EX-T-33"]], [["EX-T-22"], ["EX-T-44"]])
        _require(
            await _rows(session, client, endpoint, roots, changed)
            == instances,
            "Project selection changed after create",
        )
        offset = log.stat().st_size
        for path in created:
            path.unlink()
        await _wait_for_publications(log, offset, "delete")
        _require(
            await _rows(session, client, endpoint, roots, baseline)
            == instances,
            "Project selection changed after delete",
        )
        require_watcher(
            log.read_text(encoding="utf-8", errors="replace").splitlines(),
            "poll" if sys.platform == "darwin" else "native",
        )


async def _wait_for_publications(log, offset, operation):
    prefix = f"Workbench INFO database_edit operation={operation} table=atoms "
    pending = {"reference=EX-T-33", "reference=EX-T-44"}
    deadline = monotonic() + _TIMEOUT
    with log.open("rb") as stream:
        while monotonic() < deadline:
            stream.seek(offset)
            for line in (
                stream.read().decode("utf-8", errors="replace").splitlines()
            ):
                if line.startswith(prefix):
                    pending.discard(line.rsplit(maxsplit=1)[-1])
            if not pending:
                return
            await asyncio.sleep(0.25)
    raise ValueError(
        f"Shared Studio canary: missing {operation} publication for {sorted(pending)}"
    )


def check_shared_projects(source, artifacts):
    """Run a cold shared canary with fixture data and no image."""
    with TemporaryDirectory(
        prefix="an-shared-canary-", dir="/tmp"
    ) as directory:
        projects = Path(directory).resolve() / "projects"
        roots = [projects / name for name in ("alpha", "beta")]
        folders = [
            _stage(source, root, number)
            for root, number in zip(roots, (11, 22), strict=True)
        ]
        with host_canary(source, projects, artifacts, shared=True) as endpoint:
            try:
                asyncio.run(
                    _exercise(
                        endpoint,
                        roots,
                        folders,
                        artifacts / "shared-host-runtime.log",
                    )
                )
            except ExceptionGroup as group:
                error = group
                while (
                    isinstance(error, ExceptionGroup)
                    and len(error.exceptions) == 1
                ):
                    error = error.exceptions[0]
                raise ValueError(
                    f"Shared Studio canary failed: {error}. Log: {artifacts}"
                ) from group
    return {
        "status": "passed",
        "projects": 2,
        "interfaces": ["mcp", "rest"],
        "watchers": "create/delete observed in both Projects",
    }
