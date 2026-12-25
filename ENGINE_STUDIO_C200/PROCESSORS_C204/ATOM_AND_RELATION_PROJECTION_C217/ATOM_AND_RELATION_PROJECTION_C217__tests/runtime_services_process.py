"""Join native Project readiness, separate services, and one MCP wire exchange."""

import argparse
import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from native_formal_spec_handoff import ENDPOINT_WITH_SPEC
from runtime_readiness_process import setup

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.service_children import (
    start_services,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
)


async def check_wire(port):
    async with (
        streamable_http_client(f"http://127.0.0.1:{port}/mcp") as (
            reads,
            writes,
        ),
        ClientSession(reads, writes) as session,
    ):
        result = await session.initialize()
        assert (
            result.server_info.name == "ANECHOIC Studio"
            and result.capabilities.tools is None
        )
        assert (await session.send_ping()).model_dump(exclude_none=True) == {}


def check(binary, image, declaration, studio):
    with TemporaryDirectory(prefix="studio-services-", dir="/tmp") as scratch:
        root = Path(scratch).resolve()
        endpoint = root / "AN-S-9001-SWE-DECLARED_PACKAGE--inspect.md"
        endpoint.write_text(ENDPOINT_WITH_SPEC, encoding="utf-8")
        owner, _, _ = setup(
            binary, root, image, "ready", declaration, (studio, endpoint)
        )
        try:
            start = owner.start_with_projection("fresh", "first", "g1")
            assert (
                start.projection_reply
                and start.projection_reply.result == owner.readiness
            )
            assert owner.readiness is not None
            with start_services(owner) as (backend, mcp):
                assert backend.process.pid != mcp.process.pid
                asyncio.run(check_wire(mcp.port))
                assert (
                    backend.process.poll() is None
                    and mcp.process.poll() is None
                )
            assert (
                backend.process.poll() is not None
                and mcp.process.poll() is not None
            )
        finally:
            owner.stop()
    print(
        "PASS native Project Ready → Backend health → MCP health → Streamable HTTP initialize and ping"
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
            getattr(args, key).resolve(strict=True)
            for key in (
                "model",
                "package",
                "lean",
                "formal_package",
                "rule_package",
            )
        )
    )
    check(args.binary.resolve(strict=True), image, args.root, args.studio)
