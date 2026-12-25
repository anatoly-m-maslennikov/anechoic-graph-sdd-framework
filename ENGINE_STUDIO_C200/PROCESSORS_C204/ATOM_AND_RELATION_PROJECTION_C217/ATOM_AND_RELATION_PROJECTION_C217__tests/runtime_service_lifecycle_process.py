"""Exercise rebuild, DB exit, and concurrent Project isolation through native C201."""

import argparse
import asyncio
from contextlib import ExitStack
from pathlib import Path
from signal import SIGTERM
from tempfile import TemporaryDirectory

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from native_formal_spec_handoff import (
    ENDPOINT_WITH_SPEC,
    all_grants,
    verify_rows,
)
from native_project_chain_process import publish_observed_edit
from runtime_canon_refresh_process import builder_stores, readback
from runtime_readiness_process import setup

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.service_children import (
    start_services,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ARCHITECTURE_C215.local_lean_compiler import (
    LocalLeanCompiler,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.ATOM_AND_RELATION_PROJECTION_C217__tests.native_projection_fixture import (
    SPEC,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
)

ENDPOINT = "AN-S-9001-SWE-DECLARED_PACKAGE--inspect.md"
MARKER = "Exercise the native Structure handoff"


def start_project(
    owned, binary, image, root, carriers, *, extra_grants=all_grants
):
    root.mkdir(mode=0o700)
    endpoint = root / ENDPOINT
    endpoint.write_text(ENDPOINT_WITH_SPEC, encoding="utf-8")
    declaration, studio = carriers
    owner, _, _ = setup(
        binary,
        root,
        image,
        "ready",
        declaration,
        (studio, endpoint),
        extra_grants=extra_grants,
        project_id=root.name,
    )
    owned.callback(owner.stop)
    start = owner.start_with_projection("fresh", "first", "g1")
    assert (
        start.projection_reply
        and start.projection_reply.result == owner.readiness
    )
    assert owner.readiness is not None
    readback(owner, 1, MARKER)
    return owner


def rebuild(owner, image, blueprint, compiler):
    previous = owner.readiness
    assert previous is not None
    stores = builder_stores(owner)
    result, refresh = owner.rebuild_ready_canon(
        stores,
        "running",
        blueprint,
        image.lean,
        compiler,
        reuse_canonical_imports=True,
    )
    assert result.projection == previous
    commits = (
        result.model.commit_id,
        result.structure.commit_id,
        result.architecture.commit_id,
    )
    assert all(commits) and len(set(commits)) == 3
    verify_rows(stores.architecture, result.structure)
    refreshed = refresh.result
    assert refreshed is not None and refreshed == owner.readiness
    assert (
        refreshed.staged == previous.staged
        and refreshed.database_commit != previous.database_commit
    )
    assert refreshed.job.model_basis == result.model.basis
    readback(owner, 1, MARKER)
    print(
        "PASS same-generation Canon refresh while Backend and MCP are live",
        flush=True,
    )


def stop_db_and_edit_peer(owner, peer):
    previous = peer.readiness
    assert previous is not None
    db = owner.process
    assert db is not None and db.poll() is None
    db.terminate()
    code = db.wait(timeout=5)
    assert code in (0, -SIGTERM), code
    assert (
        owner.process is db
        and owner.readiness is None
        and peer.readiness == previous
    )
    marker = "Only the second Project changes"
    (peer.admission.control_root / ENDPOINT).write_text(
        ENDPOINT_WITH_SPEC.replace(MARKER, marker), encoding="utf-8"
    )
    published = publish_observed_edit(peer, "peer-edit", "g2", previous)
    assert peer.readiness == published and owner.readiness is None
    readback(peer, 2, marker)
    print(
        "PASS first DB exited; independent second Project retained Ready and published g2",
        flush=True,
    )


async def exercise_services(
    backend, mcp, primary, peer, image, blueprint, compiler
):
    async with (
        streamable_http_client(f"http://127.0.0.1:{mcp.port}/mcp") as (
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
        await asyncio.to_thread(rebuild, primary, image, blueprint, compiler)
        await session.send_ping()
        await asyncio.to_thread(stop_db_and_edit_peer, primary, peer)
        await session.send_ping()
        assert backend.process.poll() is None and mcp.process.poll() is None
        print(
            "PASS same MCP session answers after rebuild and after DB exit",
            flush=True,
        )


def check(binary, image, carriers, blueprint):
    with (
        TemporaryDirectory(prefix="studio-lifecycle-", dir="/tmp") as scratch,
        ExitStack() as owned,
    ):
        root = Path(scratch).resolve()
        primary = start_project(owned, binary, image, root / "one", carriers)
        peer = start_project(owned, binary, image, root / "two", carriers)
        assert primary.admission.scope.project != peer.admission.scope.project
        assert (
            primary.admission.scope.instance_id
            != peer.admission.scope.instance_id
        )
        assert primary.admission.database_path != peer.admission.database_path
        compiler = LocalLeanCompiler(
            image.lean,
            root / "compiler",
            SPEC.parent / "_SPEC/FORMAL_LEAN/policy-library",
        )
        with start_services(primary) as (backend, mcp):
            asyncio.run(
                exercise_services(
                    backend, mcp, primary, peer, image, blueprint, compiler
                )
            )
        assert (
            backend.process.poll() is not None
            and mcp.process.poll() is not None
        )
        owned.close()
        for owner in (primary, peer):
            assert (
                owner.process is not None and owner.process.poll() is not None
            )
            assert (
                owner.staging is not None and not owner.staging.status.active
            )
        print(
            "PASS both Runtime owners settled their children and watchers",
            flush=True,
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
        "blueprint",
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
    check(
        args.binary.resolve(strict=True),
        image,
        (args.root, args.studio),
        args.blueprint.resolve(strict=True),
    )
