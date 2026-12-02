"""Exercise the candidate's MCP surface in a host-only Project copy."""

import asyncio
from contextlib import closing
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory, mkdtemp
from time import monotonic
from urllib.parse import quote

from ._dev_canary_probe import _Probe
from ._release_canary_shared_projects import check_shared_projects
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
        probe.publication_pending = False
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
    from ._canary_restart import require_loader, wait_for_watcher

    with host_canary(source, project, artifacts) as endpoint:
        loader = (
            "python"
            if os.getenv("ANECHOIC_ATOM_INGEST") == "python"
            else "rust"
        )
        with (artifacts / "host-runtime.log").open(
            encoding="utf-8", errors="replace"
        ) as log:
            require_loader(log, loader)
        mode = "poll" if sys.platform == "darwin" else "native"
        wait_for_watcher(
            lambda: (
                (artifacts / "host-runtime.log")
                .read_text(encoding="utf-8", errors="replace")
                .splitlines()
            ),
            mode,
        )
        report["atom_loader"] = loader
        report["atom_watcher"] = {"loader": "rust", "mode": mode}
        print(f"Dev E2E Atom Loader: {loader}", flush=True)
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
    report["shared_projects"] = check_shared_projects(source, artifacts)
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
