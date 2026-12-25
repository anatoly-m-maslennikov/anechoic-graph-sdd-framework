"""Check the launched local Studio image without printing Project credentials."""

import argparse
import csv
import io
import json
import subprocess
from functools import partial
from pathlib import Path
from urllib.parse import urlencode

import httpx

from .stage1_effect_cases import Stage1EffectCases

CREATE = "atom_lifecycle_create_update_atom"
STATUS = "atom_lifecycle_change_atom_status"
REQUIRED_TOOLS = {"query_run", CREATE, STATUS}
EFFECT_TRANSPORT_TIMEOUT = httpx.Timeout(
    connect=5.0, read=None, write=5.0, pool=5.0
)


def rpc_result(reply, operation):
    body = reply.json()
    if "error" in body:
        raise RuntimeError(f"{operation}: {body['error']}")
    return body["result"]


def check_tool_catalog(request):
    listing = rpc_result(request("tools/list", number=4), "tools/list")
    names = [tool["name"] for tool in listing["tools"]]
    if set(names) != REQUIRED_TOOLS or len(names) != len(REQUIRED_TOOLS):
        raise RuntimeError(
            "Studio MCP catalog differs from the exact release tool set"
        )
    print(
        "PASS Studio advertises exactly query_run and both Atom lifecycle tools"
    )


def _csv_fixture(case):
    fixture = case.get("csv_fixture")
    if not isinstance(fixture, dict) or set(fixture) != {"sql", "columns", "rows"}:
        raise RuntimeError("Generated CSV fixture is malformed")
    sql, columns, rows = fixture["sql"], fixture["columns"], fixture["rows"]
    if (
        not isinstance(sql, str)
        or not sql.strip()
        or "\x00" in sql
        or not isinstance(columns, list)
        or not all(isinstance(column, str) for column in columns)
        or not isinstance(rows, list)
        or any(
            not isinstance(row, list)
            or len(row) != len(columns)
            or not all(isinstance(value, str) for value in row)
            for row in rows
        )
    ):
        raise RuntimeError("Generated CSV fixture is not a rectangular string matrix")
    return sql, columns, rows


def _checked_csv_file(project_root, payload, columns, rows):
    if not isinstance(project_root, Path):
        raise RuntimeError("CSV verification requires the explicit host Project root")
    root = project_root.resolve(strict=True)
    if not root.is_dir():
        raise RuntimeError("CSV verification Project root is not a directory")
    if not isinstance(payload, dict) or set(payload) != {"result_file"}:
        raise RuntimeError("query_run CSV reply included inline or extra result data")
    result_file = payload["result_file"]
    if not isinstance(result_file, dict) or set(result_file) != {"path", "format"}:
        raise RuntimeError("query_run CSV result-file reply is malformed")
    relative, result_format = result_file["path"], result_file["format"]
    if (
        not isinstance(relative, str)
        or not isinstance(result_format, str)
        or result_format != "csv"
        or relative.startswith("/")
        or "\\" in relative
    ):
        raise RuntimeError("query_run CSV result-file path or format is invalid")
    path = root / relative
    try:
        resolved = path.resolve(strict=True)
        resolved.relative_to(root)
    except (OSError, ValueError) as error:
        raise RuntimeError("query_run CSV file is outside the selected Project") from error
    if (
        resolved != path
        or path.parent != root / ".anechoic_tmp" / "query_results"
        or path.suffix != ".csv"
    ):
        raise RuntimeError("query_run CSV result-file path is not an exact Project file")
    try:
        raw = path.read_bytes()
        actual = list(csv.reader(io.StringIO(raw.decode("utf-8"), newline="")))
    except (OSError, UnicodeError, csv.Error) as error:
        raise RuntimeError("query_run CSV result file is not readable UTF-8 CSV") from error
    if actual != [columns, *rows]:
        raise RuntimeError("query_run CSV result file differs from the generated fixture")
    return path, raw


def check_project_query(request, basis, *, stage1_cases=None):
    arguments = {
        "sql": "WITH model AS (SELECT basis FROM canon.mrt_model) SELECT basis FROM model",
        "result_format": "json_matrix",
    }
    if stage1_cases is not None:
        case = stage1_cases.next_case()
        if case is None or case["input_variant"] != "query.inline_read_only":
            raise RuntimeError("Generated trace did not select the query oracle")
        tool = stage1_cases.dispatch(case, arguments)
    else:
        tool = "query_run"
    result = rpc_result(
        request(
            "tools/call",
            number=5,
            params={
                "name": tool,
                "arguments": arguments,
            },
        ),
        tool,
    )
    payload = result.get("structuredContent")
    if (
        result.get("isError", False)
        or not isinstance(payload, dict)
        or payload.get("rows") != [[basis]]
        or payload.get("column_count") != 1
        or not isinstance(payload.get("query_id"), str)
        or not payload["query_id"].strip()
        or payload.get("has_more") is not False
        or "result_file" in payload
        or "saved_query_id" in payload
    ):
        raise RuntimeError(
            "query_run did not return the selected Project Model basis as an inline Result"
        )
    if stage1_cases is not None:
        stage1_cases.verified_effect()
    print(
        "PASS Studio query_run reads the selected Project Model basis inline"
    )


def check_project_csv(request, project_root, *, stage1_cases, cleanup_file=None):
    case = stage1_cases.next_case()
    if case is None or case["input_variant"] != "query.complete_csv":
        raise RuntimeError("Generated trace did not select the complete CSV oracle")
    sql, columns, rows = _csv_fixture(case)
    if cleanup_file is None and project_root is None:
        raise RuntimeError("CSV query requires a known host Project and cleanup control")
    arguments = {"sql": sql, "result_format": "json_matrix"}
    tool = stage1_cases.dispatch(case, arguments)
    result = rpc_result(
        request(
            "tools/call",
            number=5,
            params={"name": tool, "arguments": arguments},
        ),
        tool,
    )
    if result.get("isError", False):
        raise RuntimeError("query_run CSV invocation returned an error")
    payload = result.get("structuredContent")
    path, raw = _checked_csv_file(project_root, payload, columns, rows)
    if cleanup_file is not None:
        cleanup_file(path, raw)
    stage1_cases.verified_effect()
    print("PASS Studio query_run writes the generated complete UTF-8 CSV only")


def probed_atoms(atom_ids):
    ids = sorted(set(atom_ids))
    if not ids:
        raise ValueError(
            "Expected at least one exact Atom ID for the release probe"
        )
    literals = ", ".join(
        "'" + atom_id.replace("'", "''") + "'" for atom_id in ids
    )
    return f'FROM atom_processor.mrt_atoms WHERE "Header.Identity.ID" IN ({literals})'


def check_peer_absence(atom_ids, request):
    result = rpc_result(
        request(
            "tools/call",
            number=7,
            params={
                "name": "query_run",
                "arguments": {
                    "sql": f'SELECT "Header.Identity.ID" {probed_atoms(atom_ids)}',
                    "result_format": "json_matrix",
                },
            },
        ),
        "peer query_run",
    )
    payload = result.get("structuredContent")
    if (
        result.get("isError", False)
        or not isinstance(payload, dict)
        or payload.get("has_more") is not False
        or not isinstance(payload.get("rows"), list)
    ):
        raise RuntimeError("Expected complete peer Project Atom rows")
    if payload["rows"]:
        raise RuntimeError(
            "Peer Project sees an Atom authored in another Project"
        )
    print("PASS peer projection did not see authored Atom IDs")


def check(
    container,
    url,
    *,
    fixture=None,
    require_tools=False,
    stage1_effect_cases=None,
    effect_receipt=None,
    csv_cleanup_file=None,
):
    if require_tools != (stage1_effect_cases is not None):
        raise ValueError(
            "Tool-effect smoke requires one validated generated Stage 1 plan"
        )
    if (stage1_effect_cases is None) != (effect_receipt is None):
        raise ValueError(
            "Tool-effect smoke requires a receipt path for its generated plan"
        )
    cases = (
        Stage1EffectCases.load(stage1_effect_cases)
        if stage1_effect_cases is not None
        else None
    )
    docker = ["docker", "--context", "orbstack"]
    raw = subprocess.check_output(
        [*docker, "exec", container, "cat", "/var/lib/anechoic/session.json"]
    )
    projects = json.loads(raw)["projects"]
    bindings = {project["root"]: project for project in projects}
    if len(projects) != 2 or set(bindings) != {"/project", "/peer"}:
        raise RuntimeError(
            "Expected exactly the two disposable packaged Projects"
        )
    project, peer = bindings["/project"], bindings["/peer"]
    if project["instance"] == peer["instance"]:
        raise RuntimeError("Expected independent packaged Project instances")
    effects = None
    if require_tools:
        from .local_mcp_atom_effects import check_atom_effects

        if fixture is None or not fixture.is_dir():
            raise ValueError(
                "The packaged Atom effect probe needs the disposable host fixture"
            )
        effects = partial(check_atom_effects, fixture, stage1_cases=cases)
    ids = check_session(
        project,
        url,
        check_local_effects=effects,
        stage1_cases=cases,
        project_host_path=fixture,
        csv_cleanup_file=csv_cleanup_file,
    )
    check_session(
        peer,
        url,
        require_tools=require_tools,
        check_local_effects=partial(check_peer_absence, ids)
        if effects
        else None,
    )
    if cases is not None:
        if effect_receipt is None:
            raise RuntimeError("Validated Stage 1 plan has no receipt path")
        with Path(effect_receipt).open("x", encoding="utf-8") as receipt:
            json.dump(cases.receipt(), receipt, sort_keys=True)
            receipt.write("\n")


def _publication_read_options(method, params, budget):
    if budget is None:
        return {}
    if method != "tools/call" or (params or {}).get("name") != "query_run":
        raise ValueError("Only a publication read may use the polling budget")
    return {"timeout": budget}


def check_session(
    project,
    url,
    *,
    require_tools=False,
    check_local_effects=None,
    stage1_cases=None,
    project_host_path=None,
    csv_cleanup_file=None,
):
    assert (
        project["staging_commit"]
        and project["projection_commit"]
        and project["model_basis"]
    )
    headers = {
        "Authorization": f"Bearer {project['token']}",
        "Accept": "application/json, text/event-stream",
    }
    # Effect replies may wait for committed publication. Keep the normal
    # connection/write/pool failure handling, but never time out an in-flight
    # effect read: replaying a write after that timeout would be unsafe.
    with httpx.Client(
        base_url=url, trust_env=False, timeout=EFFECT_TRANSPORT_TIMEOUT
    ) as client:

        def request(method, *, params=None, number=None, read_budget=None):
            options = _publication_read_options(method, params, read_budget)
            data = {"jsonrpc": "2.0", "method": method}
            if params is not None:
                data["params"] = params
            if number is not None:
                data["id"] = number
            return client.post(
                "/mcp",
                headers=headers,
                json=data,
                params={
                    "root": project["root"],
                    "instance": project["instance"],
                },
                **options,
            ).raise_for_status()

        reply = request(
            "initialize",
            number=1,
            params={
                "protocolVersion": "2025-03-26",
                "capabilities": {},
                "clientInfo": {"name": "local-smoke", "version": "1"},
            },
        )
        result = reply.json()["result"]
        assert result["serverInfo"]["name"] == "ANECHOIC Studio"
        headers["Mcp-Session-Id"] = reply.headers["Mcp-Session-Id"]
        headers["MCP-Protocol-Version"] = result["protocolVersion"]
        assert request("notifications/initialized").status_code == 202
        assert request("ping", number=2, params={}).json()["result"] == {}
        query = urlencode(
            {"root": project["root"], "instance": project["instance"]}
        )
        resource = request(
            "resources/read",
            number=3,
            params={"uri": "anechoic://project/readiness?" + query},
        ).json()
        (resource_content,) = resource["result"]["contents"]
        assert json.loads(resource_content["text"]) == {"ready": True}
        observed = None
        if require_tools or check_local_effects is not None:
            check_tool_catalog(request)
        if stage1_cases is not None:
            while (case := stage1_cases.next_case()) is not None:
                if case["input_variant"] == "query.inline_read_only":
                    check_project_query(
                        request, project["model_basis"], stage1_cases=stage1_cases
                    )
                elif case["input_variant"] == "query.complete_csv":
                    check_project_csv(
                        request,
                        project_host_path,
                        stage1_cases=stage1_cases,
                        cleanup_file=csv_cleanup_file,
                    )
                elif check_local_effects is not None:
                    observed = check_local_effects(request)
                else:
                    raise RuntimeError(
                        "Generated Stage 1 trace has no lifecycle oracle"
                    )
        elif check_local_effects is not None:
            observed = check_local_effects(request)
    if stage1_cases is not None:
        stage1_cases.complete()
    print(
        "PASS Studio MCP initialize, notifications/initialized, ping, and Project readiness"
    )
    for field in ("model_basis", "staging_commit", "projection_commit"):
        print(f"{field}: {project[field]}")
    return observed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("container")
    parser.add_argument(
        "url", help="Host loopback HTTP URL of the published container port"
    )
    parser.add_argument(
        "--require-tools",
        action="store_true",
        help="Require the Studio tools and real effects",
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        help="Disposable host directory mounted at /project",
    )
    parser.add_argument(
        "--effect-cases",
        type=Path,
        help="Generated checked Stage 1 effect-case plan for --require-tools",
    )
    parser.add_argument(
        "--effect-receipt",
        type=Path,
        help="Fresh receipt written only after every generated effect verifies",
    )
    args = parser.parse_args()
    if args.require_tools != (args.effect_cases is not None):
        parser.error("--require-tools requires --effect-cases")
    if (args.effect_cases is None) != (args.effect_receipt is None):
        parser.error("--effect-cases requires --effect-receipt")
    check(
        args.container,
        args.url,
        fixture=args.fixture,
        require_tools=args.require_tools,
        stage1_effect_cases=(
            args.effect_cases.resolve(strict=True)
            if args.effect_cases is not None
            else None
        ),
        effect_receipt=args.effect_receipt,
    )
