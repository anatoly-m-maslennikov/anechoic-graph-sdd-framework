"""Join MCP lifecycle calls with C218 file settlement, C211 staging and C217 publication."""

import argparse
import asyncio
import json
import secrets
from contextlib import AsyncExitStack, ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode

from native_formal_spec_handoff import all_grants
from native_project_chain_process import publish_observed_edit
from native_projection_process import read
from runtime_service_lifecycle_process import rebuild, start_project
from runtime_shared_routing_process import enter_client, selector

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.project_discovery import (
    ProjectSelection,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.service_children import (
    start_services,
)
from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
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
from ENGINE_STUDIO_C200.TOOLS_C205.ATOM_REVISION_LIFECYCLE_TOOLS_C218.decision_basis import (
    DecisionBasis,
)
from ENGINE_STUDIO_C200.TOOLS_C205.ATOM_REVISION_LIFECYCLE_TOOLS_C218.decision_files__shared import (
    DecisionFiles,
)
from ENGINE_STUDIO_C200.TOOLS_C205.ATOM_REVISION_LIFECYCLE_TOOLS_C218.decision_requests import (
    CHANGE_STATUS,
    CREATE_UPDATE,
)


def c218_grants(scope):
    def grant(operation):
        return AdmissionContext(
            scope.project,
            scope.runtime,
            scope.instance_id,
            "project",
            "storage",
            "project-db",
            operation,
            f"C218/{operation}",
            original_component="C218",
        )

    return grant("open_read"), "RO", (grant("read_sql"),)


def grants(scope):
    return (*all_grants(scope), c218_grants(scope))


class ObservedDecisionFiles(DecisionFiles):
    failure = None

    def invoke(self, tool, arguments):
        try:
            return super().invoke(tool, arguments)
        except Exception as issue:
            self.failure = issue
            raise


def author(owner, image):
    selected = owner.admission
    opening, _, (grant,) = c218_grants(selected.scope)
    adapter = owner._adapter(opening)
    basis = DecisionBasis(
        owner, adapter, adapter.open_read("c218-reader"), grant, image
    )
    assert selected.project_declaration is not None
    selection = ProjectSelection(
        selected.project_root,
        selected.control_root,
        selected.project_declaration,
        "C00",
        "AN",
    )
    basis.verify()
    return ObservedDecisionFiles(selection, basis)


def check_revision(owner, atom_id, generation, status, marker):
    binding = owner._published_binding
    assert binding is not None
    stage = read(
        binding,
        """SELECT header::VARCHAR, content::VARCHAR FROM anechoic_loader.stg_atoms
      WHERE valid_from = ? AND json_extract_string(header, '$.atom_id') = ?""",
        [generation, atom_id],
    )
    ((header, body),) = stage
    assert (
        json.loads(header)["state"]["status"] == status
        and json.loads(body)["Summary"] == marker
    )
    rows = read(
        binding,
        """SELECT "Header.Revision.status", "Content.Summary" FROM atom_processor.mrt_atoms
      WHERE "Header.Identity.ID" = ?""",
        [atom_id],
    )
    assert rows == [[status, marker]], rows
    assert read(
        binding,
        """SELECT target FROM atom_processor.int_parsed_atom_relations
        WHERE source = ? AND relation = 'IS_CONTAINED_BY' """,
        [atom_id],
    ) == [["C14"]]


async def invoke(session, name, args):
    reply = await session.call_tool(name, arguments=args)
    assert not reply.is_error and reply.structured_content is not None, reply
    return reply.structured_content


async def await_observed_move(owner, relative_source, destination):
    assert owner.staging is not None and owner.staging._watcher is not None
    old = owner.admission.project_root / relative_source
    observed = await asyncio.to_thread(
        owner.staging._watcher.await_move, old, destination, 8
    )
    assert observed, (old, destination)


async def trace(
    session,
    owner,
    *,
    template="decision",
    body="## Decision\n\nUse the resolver\n\n## Details\n\nNative tool test\n",
    first_generation=2,
):
    prior = owner.readiness
    assert prior is not None
    created = (
        await invoke(
            session,
            CREATE_UPDATE,
            {
                "header": {
                    "atom_family": "SPEC",
                    "container": {"component": "C14"},
                    "tier": 1,
                    "context": {"template": template, "viewpoint": "SPEC"},
                },
                "summary": "Choose the resolver",
                "content": body,
            },
        )
    )["source"]
    atom_id = created["atom_id"]
    assert set(created) == {
        "atom_id",
        "ref_id",
        "status",
        "version",
        "updated_at",
        "filename",
        "path",
        "header",
        "content",
    }
    assert isinstance(created["header"], str) and created["status"] == "draft"
    draft = await asyncio.to_thread(
        publish_observed_edit, owner, "created", f"g{first_generation}", prior
    )
    check_revision(
        owner, atom_id, first_generation, "draft", "Choose the resolver"
    )
    edited = (
        await invoke(
            session,
            CREATE_UPDATE,
            {
                "atom_id": created["ref_id"],
                "edit": True,
                "summary": "Choose the checked resolver",
                "expected_updated_at": created["updated_at"],
            },
        )
    )["source"]
    assert (
        edited["ref_id"] == created["ref_id"]
        and edited["updated_at"] != created["updated_at"]
    )
    if edited["path"] != created["path"]:
        await await_observed_move(
            owner,
            created["path"],
            owner.admission.project_root / edited["path"],
        )
    changed = await asyncio.to_thread(
        publish_observed_edit,
        owner,
        "edited",
        f"g{first_generation + 1}",
        draft,
    )
    check_revision(
        owner,
        atom_id,
        first_generation + 1,
        "draft",
        "Choose the checked resolver",
    )
    ready = await invoke(
        session,
        CHANGE_STATUS,
        {"atom_id": atom_id, "version": 1, "target_status": "ready"},
    )
    assert ready == {"ref_id": f"{atom_id}@1"}
    destinations = tuple(owner.admission.control_root.rglob(f"{atom_id}-*.md"))
    assert len(destinations) == 1, destinations
    await await_observed_move(owner, edited["path"], destinations[0])
    await asyncio.to_thread(
        publish_observed_edit,
        owner,
        "marked-ready",
        f"g{first_generation + 2}",
        changed,
    )
    check_revision(
        owner,
        atom_id,
        first_generation + 2,
        "ready",
        "Choose the checked resolver",
    )
    for old in (created, edited):
        assert not (owner.admission.project_root / old["path"]).exists()
    return atom_id


async def exercise(mcp, owner, peer, token, peer_token):
    url = f"http://127.0.0.1:{mcp.port}/mcp?" + urlencode(selector(owner))
    async with AsyncExitStack() as stack:
        _, valid = await enter_client(stack, url, token, tools_expected=True)
        _, foreign = await enter_client(
            stack, url, peer_token, tools_expected=True
        )
        assert {entry.name for entry in (await valid.list_tools()).tools} == {
            CREATE_UPDATE,
            CHANGE_STATUS,
        }
        denied = await foreign.call_tool(
            CHANGE_STATUS,
            arguments={
                "atom_id": "AN-S-9002",
                "version": 1,
                "target_status": "ready",
            },
        )
        assert denied.is_error and denied.structured_content == {
            "error": "route_unavailable"
        }
        original_peer = peer.readiness
        saved = await trace(valid, owner)
        assert original_peer == peer.readiness
        assert (
            read(
                peer._published_binding,
                'SELECT "Header.Identity.ID" FROM atom_processor.mrt_atoms '
                'WHERE "Header.Identity.ID" = ?',
                [saved],
            )
            == []
        )
        print(
            "PASS exact catalog, foreign refusal, three settled tool calls, and g2–g4 native publish",
            flush=True,
        )


def check(binary, image, carriers, blueprint):
    with (
        TemporaryDirectory(prefix="studio-tools-", dir="/tmp") as location,
        ExitStack() as stack,
    ):
        root = Path(location).resolve()
        a = start_project(
            stack, binary, image, root / "one", carriers, extra_grants=grants
        )
        b = start_project(stack, binary, image, root / "two", carriers)
        compiler = LocalLeanCompiler(
            image.lean,
            root / "compiler",
            SPEC.parent / "_SPEC/FORMAL_LEAN/policy-library",
        )
        rebuild(a, image, blueprint, compiler)
        ta, tb = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        tools = author(a, image)
        with start_services(
            a,
            project_bindings=((a, ta), (b, tb)),
            tools={a.admission.scope.instance_id: tools},
        ) as (_, mcp):
            try:
                asyncio.run(exercise(mcp, a, b, ta, tb))
            except Exception:
                if tools.failure is not None:
                    raise tools.failure from None
                raise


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
