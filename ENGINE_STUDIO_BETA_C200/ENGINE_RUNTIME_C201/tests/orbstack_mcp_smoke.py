"""Check the launched local Beta image without printing Project credentials."""

import argparse
import json
import subprocess
from functools import partial
from pathlib import Path
from urllib.parse import urlencode

import httpx

CREATE = "atom_lifecycle_create_update_atom"
STATUS = "atom_lifecycle_change_atom_status"
REQUIRED_TOOLS = {"query_run", CREATE, STATUS}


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
            "Beta MCP catalog differs from the exact release tool set"
        )
    print(
        "PASS Beta advertises exactly query_run and both Atom lifecycle tools"
    )


def check_project_query(request, basis):
    result = rpc_result(
        request(
            "tools/call",
            number=5,
            params={
                "name": "query_run",
                "arguments": {
                    "sql": "WITH model AS (SELECT basis FROM canon.mrt_model) SELECT basis FROM model",
                    "result_format": "json_matrix",
                },
            },
        ),
        "query_run",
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
    print("PASS Beta query_run reads the selected Project Model basis inline")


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


def check(container, url, *, fixture=None, require_tools=False):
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
    if (
        project["instance"] == peer["instance"]
        or project["token"] == peer["token"]
    ):
        raise RuntimeError("Expected independent packaged Project sessions")
    effects = None
    if require_tools:
        from .local_mcp_atom_effects import check_atom_effects

        if fixture is None or not fixture.is_dir():
            raise ValueError(
                "The packaged Atom effect probe needs the disposable host fixture"
            )
        effects = partial(check_atom_effects, fixture)
    ids = check_session(
        project, url, check_local_effects=effects, other_project=peer
    )
    check_session(
        peer,
        url,
        require_tools=require_tools,
        other_project=project,
        check_local_effects=partial(check_peer_absence, ids)
        if effects
        else None,
    )


def check_session(
    project,
    url,
    *,
    require_tools=False,
    check_local_effects=None,
    other_project=None,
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
    with httpx.Client(base_url=url, trust_env=False) as client:

        def request(method, *, params=None, number=None):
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
        assert result["serverInfo"]["name"] == "ANECHOIC Beta"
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
        if other_project is not None:
            other = urlencode(
                {
                    "root": other_project["root"],
                    "instance": other_project["instance"],
                }
            )
            denied = request(
                "resources/read",
                number=6,
                params={"uri": "anechoic://project/readiness?" + other},
            ).json()
            if (
                denied.get("error", {}).get("code") != -32602
                or "result" in denied
            ):
                raise RuntimeError(
                    "A Project credential did not receive the expected foreign Project refusal"
                )
            print(
                "PASS MCP readiness refuses a foreign Project under this session credential",
                flush=True,
            )
        if require_tools or check_local_effects is not None:
            check_tool_catalog(request)
            check_project_query(request, project["model_basis"])
        observed = (
            check_local_effects(request)
            if check_local_effects is not None
            else None
        )
    print(
        "PASS Beta MCP initialize, notifications/initialized, ping, and Project readiness"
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
        help="Require the Beta tools and real effects",
    )
    parser.add_argument(
        "--fixture",
        type=Path,
        help="Disposable host directory mounted at /project",
    )
    args = parser.parse_args()
    check(
        args.container,
        args.url,
        fixture=args.fixture,
        require_tools=args.require_tools,
    )
