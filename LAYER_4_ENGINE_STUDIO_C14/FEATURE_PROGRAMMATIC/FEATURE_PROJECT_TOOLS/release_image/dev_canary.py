"""Exercise the candidate's MCP surface in a host-only Project copy."""

import asyncio
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from ._dev_canary_fixtures import seed_editable_drafts
from ._dev_canary_lifecycle import exercise_lifecycle
from ._dev_canary_queries import exercise_queries

_RELEASE_ENTRY = Path("LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/release.py")


class _Probe:
    def __init__(self, session, project, tools, report):
        self.session = session
        self.project = project
        self.tools = tools
        self.report = report
        self.remaining = set(tools)
        self.failed = False

    def record(self, tool, start, error, case=None):
        entry = {
            "tool": tool,
            "elapsed_seconds": round(monotonic() - start, 3),
            "status": "failed" if error else "passed",
        }
        if case:
            entry["case"] = case
        if error:
            entry["error"] = error
            self.failed = True
        self.report.append(entry)
        print(f"Dev E2E Canary {entry}", flush=True)

    async def __call__(
        self,
        tool,
        /,
        *,
        expected=None,
        refused_field=None,
        case=None,
        **arguments,
    ):
        if tool not in self.tools:
            return {}
        self.remaining.discard(tool)
        start = monotonic()
        print(f"Dev E2E Canary calling {tool}", flush=True)
        result = await self.session.call_tool(
            tool, {"project_root": str(self.project), **arguments}
        )
        data = result.structured_content
        error = _reply_error(tool, result, data, expected, refused_field)
        self.record(tool, start, error, case)
        return {} if error else data


def _reply_error(tool, result, data, expected, refused_field):
    if not isinstance(data, dict) or not data:
        return "missing structured MCP reply"
    errors = data.get("errors") or []
    if refused_field:
        if (
            data.get("status") == "failed"
            and data.get("effects") == []
            and any(
                error["code"] == "invalid_input"
                and error.get("field") == refused_field
                for error in errors
            )
        ):
            return None
        return f"expected refusal for {refused_field}"
    failure = {"failed", "blocked", "needs_input"}
    if (
        result.is_error
        or data.get("status") in failure
        or data.get("outcome") in failure
        or data.get("valid") is False
        or (
            tool.startswith("atom_lifecycle_")
            and data.get("status") != "completed"
        )
    ):
        return str(errors or data.get("diagnostics") or "tool action failed")
    if expected:
        mismatched = [
            key for key, value in expected.items() if data.get(key) != value
        ]
        if mismatched:
            return f"unexpected readback for {', '.join(mismatched)}"
    return None


async def _exercise(source, project, selection, run_id, report, drafts):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    engine = source / "LAYER_4_ENGINE_STUDIO_C14"
    environment = dict(
        os.environ,
        PYTHONPATH=str(engine),
        ANECHOIC_RUNTIME_PROFILE="host-test",
        ANECHOIC_ARCHIVES="load",
    )
    environment.pop("ANECHOIC_RUNTIME_NAMESPACE", None)
    environment.setdefault("ANECHOIC_TEST_IMAGE_DEADLINES", "0")
    server = StdioServerParameters(
        command=sys.executable,
        args=[
            "-B",
            "-P",
            "-m",
            "MCP_PATCHBAY_C21.FEATURE_MCP.server",
            "--project-root",
            str(project),
            "--control-root",
            selection["control_root"],
        ],
        env=environment,
        cwd=str(engine),
    )
    async with stdio_client(server) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            tools = {tool.name for tool in (await session.list_tools()).tools}
            if not tools:
                raise ValueError("The selected Project published no MCP tools")
            probe = _Probe(session, project, tools, report)
            await exercise_queries(probe, selection, run_id)
            await exercise_lifecycle(probe, selection, drafts)
            await probe("workbench_abort")
            await probe("query_rebuild", target="atoms")
            for tool in sorted(probe.remaining):
                probe.record(tool, monotonic(), "no Dev E2E Canary case")
            return int(probe.failed)


def _copy_release_entrypoint(root, project):
    path = root / _RELEASE_ENTRY
    if path.is_file() and path.resolve() == path:
        dest = project / _RELEASE_ENTRY
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)


def run_dev_canary(source, root, selection, run_id, report):
    from ._release_canary import _stage_canary_project
    from ._release_canary_support import _selection, _verify_manifest

    selection = _selection(selection)
    _verify_manifest(root, selection)
    started = monotonic()
    with TemporaryDirectory(prefix="anechoic-dev-canary-") as temporary:
        project = Path(temporary).resolve()
        _stage_canary_project(root, project, selection)
        _copy_release_entrypoint(source, project)
        drafts = seed_editable_drafts(project, selection)
        report["staging_seconds"] = round(monotonic() - started, 3)
        return asyncio.run(
            _exercise(
                source, project, selection, run_id, report["tools"], drafts
            )
        )
