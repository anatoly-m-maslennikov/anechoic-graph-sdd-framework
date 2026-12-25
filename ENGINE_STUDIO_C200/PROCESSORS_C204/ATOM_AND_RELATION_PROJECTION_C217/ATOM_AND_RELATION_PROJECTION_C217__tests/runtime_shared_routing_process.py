"""Route two native Projects through the same C206/C207 processes."""

import argparse
import asyncio
import json
import secrets
from contextlib import AsyncExitStack, ExitStack
from pathlib import Path
from signal import SIGTERM
from tempfile import TemporaryDirectory
from urllib.parse import urlencode

import httpx2
from mcp import ClientSession, types
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.exceptions import MCPError
from runtime_service_lifecycle_process import start_project

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.service_children import (
    start_services,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
)


def selector(owner, instance_owner=None):
    return {
        "root": str(owner.admission.project_root),
        "instance": (instance_owner or owner).admission.scope.instance_id,
    }


def resource(target):
    return "anechoic://project/readiness?" + urlencode(target)


async def enter_client(stack, url, token, *, tools_expected=False):
    client = await stack.enter_async_context(
        httpx2.AsyncClient(
            headers={"Authorization": f"Bearer {token}"}, trust_env=False
        )
    )
    reads, writes = await stack.enter_async_context(
        streamable_http_client(url, http_client=client)
    )
    session = await stack.enter_async_context(ClientSession(reads, writes))
    initialized = await session.initialize()
    assert (initialized.capabilities.tools is not None) == tools_expected
    return client, session


async def readiness(client, session, backend_url, target, expected):
    response = await client.get(backend_url, params=target)
    assert response.status_code == 200 and response.json() == {
        "ready": expected
    }
    answer = await session.read_resource(resource(target))
    assert (
        isinstance(answer, types.ReadResourceResult)
        and len(answer.contents) == 1
    )
    (item,) = answer.contents
    assert isinstance(item, types.TextResourceContents) and json.loads(
        item.text
    ) == {"ready": expected}


async def denied(client, session, backend_url, target):
    response = await client.get(backend_url, params=target)
    assert response.status_code == 404
    try:
        await session.read_resource(resource(target))
    except MCPError as error:
        assert error.code == types.INVALID_PARAMS, error
    else:
        raise AssertionError("Mixed or foreign binding unexpectedly admitted")


def stop_db(owner):
    db = owner.process
    assert db is not None and db.poll() is None
    db.terminate()
    code = db.wait(timeout=5)
    assert code in (0, -SIGTERM), code


async def check_wire(backend, mcp, a, b, token_a, token_b, *, unlisted=None):
    backend_url = f"http://127.0.0.1:{backend.port}/project-readiness"
    mcp_url = f"http://127.0.0.1:{mcp.port}/mcp"
    async with AsyncExitStack() as clients:
        client_a, session_a = await enter_client(clients, mcp_url, token_a)
        client_b, session_b = await enter_client(clients, mcp_url, token_b)
        await readiness(client_a, session_a, backend_url, selector(a), True)
        await readiness(client_b, session_b, backend_url, selector(b), True)
        await readiness(client_a, session_a, backend_url, selector(a), True)
        await denied(client_a, session_a, backend_url, selector(a, b))
        await denied(client_a, session_a, backend_url, selector(b))
        if unlisted is not None:
            await denied(
                client_a,
                session_a,
                backend_url,
                {**selector(a), "root": str(unlisted)},
            )
            print("PASS unlisted Project is not routable", flush=True)
        print(
            "PASS A → B → A via one service pair; mixed and foreign bindings refused",
            flush=True,
        )
        await asyncio.to_thread(stop_db, a)
        await readiness(client_a, session_a, backend_url, selector(a), False)
        await readiness(client_b, session_b, backend_url, selector(b), True)
        await session_a.send_ping()
        assert backend.process.poll() is None and mcp.process.poll() is None
        print(
            "PASS DB A stopped: A not Ready, B Ready, same MCP session still answers",
            flush=True,
        )


def check(binary, image, carriers):
    with (
        TemporaryDirectory(prefix="studio-routing-", dir="/tmp") as scratch,
        ExitStack() as owned,
    ):
        root = Path(scratch).resolve()
        a = start_project(owned, binary, image, root / "one", carriers)
        b = start_project(owned, binary, image, root / "two", carriers)
        token_a, token_b = (secrets.token_urlsafe(32) for _ in range(2))
        with start_services(
            a, project_bindings=((a, token_a), (b, token_b))
        ) as (backend, mcp):
            asyncio.run(check_wire(backend, mcp, a, b, token_a, token_b))
        assert (
            backend.process.poll() is not None
            and mcp.process.poll() is not None
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (
        "binary",
        "model",
        "package",
        "lean",
        "formal_package",
        "rule_package",
        "root",
        "studio",
    ):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    image = ImageBasis(
        *(
            getattr(args, name).resolve(strict=True)
            for name in (
                "model",
                "package",
                "lean",
                "formal_package",
                "rule_package",
            )
        )
    )
    check(args.binary.resolve(strict=True), image, (args.root, args.studio))
