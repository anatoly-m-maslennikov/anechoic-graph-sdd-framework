"""Exercise the candidate's MCP surface in a host-only Project copy."""

import asyncio
from contextlib import closing
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory, mkdtemp
from time import monotonic
from urllib.parse import quote

from .dev_e2e.dev_e2e__shared import (
    check_api,
    dev_canary_progress,
    exercise_lifecycle,
    exercise_queries,
    host_canary,
    prepare_browser,
    run_browser,
    seed_editable_drafts,
)

_RELEASE_ENTRY = Path("LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/release.py")


class _Probe:
    def __init__(self, session, project, tools, report):
        self.session = session
        self.project = project
        self.tools = tools
        self.report = report
        self.remaining = set(tools)
        self.failed = False
        self.seen = set()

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
        self.seen.add(tool)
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


async def _run_scenarios(probe, selection, run_id, drafts, prior, report):
    advertised = sorted(probe.tools)
    previous = (
        prior.get("mcp_cases", {})
        if prior.get("advertised_tools") == advertised
        else {}
    )
    cases = report["mcp_cases"] = {}
    report["advertised_tools"] = advertised

    async def run_case(case_id, action, *args, **kwargs):
        saved = previous.get(case_id, {})
        if saved.get("status") == "passed":
            cases[case_id] = saved
            probe.remaining.difference_update(saved["tools"])
            return
        probe.failed = False
        probe.seen.clear()
        try:
            await action(*args, **kwargs)
        except Exception as error:
            probe.record(
                case_id, monotonic(), str(error) or type(error).__name__
            )
        cases[case_id] = {
            "status": "failed" if probe.failed else "passed",
            "tools": sorted(probe.seen),
            "revision": report.get("case_revision"),
        }

    await exercise_queries(run_case, probe, selection, run_id)
    await exercise_lifecycle(run_case, probe, selection, drafts)
    await run_case("abort", probe, "workbench_abort")
    if report.get("suite_selection", {}).get("console") == "unchanged":
        await run_case(
            "query-rebuild",
            probe,
            "query_rebuild",
            target="all",
            expected={"status": "ready", "target": "all"},
        )
    else:
        probe.remaining.discard("query_rebuild")
    for tool in sorted(probe.remaining):
        probe.record(tool, monotonic(), "no Dev E2E Canary case")
    return bool(probe.remaining) or not _all_passed(cases)


async def _exercise(
    endpoint, project, selection, run_id, report, drafts, prior
):
    from httpx2 import AsyncClient
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    async with (
        AsyncClient(trust_env=False, timeout=None) as client,
        streamable_http_client(
            endpoint + "/anechoic/mcp", http_client=client
        ) as streams,
        ClientSession(*streams) as session,
    ):
        await session.initialize()
        tools = {tool.name for tool in (await session.list_tools()).tools}
        if not tools:
            raise ValueError("The selected Project published no MCP tools")
        probe = _Probe(session, project, tools, report.setdefault("tools", []))
        return await _run_scenarios(
            probe, selection, run_id, drafts, prior, report
        )


def _all_passed(cases):
    return bool(cases) and all(
        row.get("status") == "passed" for row in cases.values()
    )


def _check_browser(
    source, project, endpoint, selection, artifacts, report, prior
):
    previous = prior.get("browser_cases", {})
    if _all_passed(previous):
        report["browser_cases"] = previous
        return False
    try:
        from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
            AdmissionClient,
        )

        prepare_browser(source)
        with closing(AdmissionClient()) as select:
            binding = select(project, selection["control_root"])
        runtime = binding.parameters.get("runtime", {})
        workbench = runtime.get("iwe_console", runtime.get("workbench", {}))
        project_name = quote(selection["project_name"], safe="")
        results = run_browser(
            source,
            f"{endpoint}/anechoic/workbench/{project_name}",
            artifacts / "browser",
            previous,
            graph_enabled=workbench.get("import_graph") is not False,
        )
    except Exception as error:
        report["browser_error"] = str(error)
        return True
    for case_id, row in results.items():
        old = previous.get(case_id, {})
        row["revision"] = (
            old.get("revision")
            if old.get("status") == "passed"
            else report.get("case_revision")
        )
    report["browser_cases"] = results
    return not _all_passed(results)


def _copy_release_entrypoint(root, project):
    path = root / _RELEASE_ENTRY
    if path.is_file() and path.resolve() == path:
        dest = project / _RELEASE_ENTRY
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)


def _run_host_checks(
    source, project, artifacts, selection, run_id, report, drafts, prior
):
    with host_canary(source, project, artifacts) as endpoint:
        try:
            report["api"] = check_api(endpoint, project, selection)
            api_failed = False
        except Exception as error:
            report["api"] = {"status": "failed", "error": str(error)}
            api_failed = True
        suites = report["suite_selection"]
        mcp_failed = False
        if suites["mcp"] != "unchanged":
            try:
                mcp_failed = asyncio.run(
                    _exercise(
                        endpoint,
                        project,
                        selection,
                        run_id,
                        report,
                        drafts,
                        prior,
                    )
                )
            except Exception as error:
                report["mcp_error"] = str(error)
                mcp_failed = True
        browser_failed = suites["console"] != "unchanged" and _check_browser(
            source, project, endpoint, selection, artifacts, report, prior
        )
    return api_failed or mcp_failed or browser_failed


def run_dev_canary(source, root, selection, run_id, report, *, context=None):
    from ._canary_restart import retain_database
    from ._release_canary import _stage_canary_project
    from ._release_canary_support import _selection, _verify_manifest

    selection = _selection(selection)
    _verify_manifest(root, selection)
    prior = dev_canary_progress(source, root, run_id, context, report)
    reports = source / ".anechoic_tmp/test_reports"
    reports.mkdir(parents=True, exist_ok=True)
    artifacts = Path(mkdtemp(dir=reports, prefix="dev-e2e-"))
    report["artifacts"] = str(artifacts)
    started = monotonic()
    with TemporaryDirectory(dir=artifacts, prefix="project-") as temporary:
        project = Path(temporary).resolve()
        report.update(archive_scope="fixture", startup="cold")
        _stage_canary_project(root, project, selection, skip_archives=True)
        _copy_release_entrypoint(source, project)
        drafts = seed_editable_drafts(project, selection)
        report["staging_seconds"] = round(monotonic() - started, 3)
        failed = _run_host_checks(
            source,
            project,
            artifacts,
            selection,
            run_id,
            report,
            drafts,
            prior,
        )
        if context is not None and not failed:
            retain_database(project, artifacts, selection["seed_ref"], report)
    return int(failed)
