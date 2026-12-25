"""Retain one Project declaration, rebuild C213 and refresh the exact C211 generation."""

import argparse
import asyncio
import secrets
from contextlib import AsyncExitStack
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlencode

from native_formal_spec_handoff import ENDPOINT_WITH_SPEC, verify_rows
from native_project_chain_process import publish_observed_edit
from runtime_canon_refresh_process import builder_stores
from runtime_decision_tools_process import author, c218_grants, trace
from runtime_decision_tools_process import grants as tool_grants
from runtime_effective_projection_process import CARRIER
from runtime_readiness_process import setup
from runtime_shared_routing_process import enter_client, selector

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.canon_rebuild import (
    ProjectConfigBuild,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.formal_work import (
    FormalTrigger,
    FormalWorkReader,
)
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
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_MODEL_C213.lean_engine.check_project_model_package import (
    DECLARATION,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_MODEL_C213.project_config_inputs import (
    read_project_config,
)

HEADER = """---
atom_family: PROJECT_CONFIG
atom_id: AN-PC-1000
structure:
  container: {component: C00}
context: {template: model_declaration, viewpoint: ONT/CONT}
state: {status: active, version: 1}
---

"""


def formal_work_grants(scope):
    opening, mode, (read,) = c218_grants(scope)
    return (
        replace(
            opening, original_component="C201", authority_ref="C201/open_read"
        ),
        mode,
        (
            replace(
                read, original_component="C201", authority_ref="C201/read_sql"
            ),
        ),
    )


def project_grants(scope):
    return (*tool_grants(scope), formal_work_grants(scope))


async def project_tool_trace(mcp, owner, credential):
    url = f"http://127.0.0.1:{mcp.port}/mcp?" + urlencode(selector(owner))
    async with AsyncExitStack() as stack:
        _, client = await enter_client(
            stack, url, credential, tools_expected=True
        )
        return await trace(
            client,
            owner,
            template="project_axiom",
            body="## Project Axiom Text\n\nChecked under the effective Model.\n",
            first_generation=3,
        )


def check(binary, image, root_carrier, studio, blueprint):
    with TemporaryDirectory(prefix="c217-intake-", dir="/tmp") as scratch:
        root = Path(scratch).resolve()
        carrier = (
            root
            / "AN-PC-1000-CONT-MODEL_DECLARATION--declare-project-axiom.md"
        )
        carrier.write_text(HEADER + DECLARATION, encoding="utf-8")
        endpoint = root / "AN-S-9001-SWE-DECLARED_PACKAGE--inspect.md"
        endpoint.write_text(ENDPOINT_WITH_SPEC, encoding="utf-8")
        compiler = LocalLeanCompiler(
            image.lean,
            root / "compiler",
            SPEC.parent / "_SPEC/FORMAL_LEAN/policy-library",
        )
        owner, grants, _ = setup(
            binary,
            root,
            image,
            "ready",
            root_carrier,
            (studio, endpoint, carrier),
            extra_grants=project_grants,
        )
        try:
            started = owner.start_with_projection("fresh", "initial", "g1")
            assert owner.readiness is not None, started
            adapter = owner._adapter(grants.projection_ro)
            handle = adapter.open_read("config-intake")
            rows = adapter.read_sql(
                handle,
                "published-config",
                """
              SELECT m."Header.Identity.Role", m."Header.Directive.Template", m."Header.Revision.status",
                     m."Header.Directive.Project Config.Viewpoint", m."Content.Formal Declaration",
                     json_extract_string(s.content, '$."Formal Declaration"')
              FROM atom_processor.mrt_atoms m JOIN anechoic_loader.stg_atoms s
                ON s.filepath = m."Header.Carrier.File.path"
              WHERE m."Header.Identity.ID" = ?""",
                ["AN-PC-1000"],
                context=grants.projection_read,
            )["data"]["rows"]
            assert len(rows) == 1 and rows[0][:4] == [
                "Project Config",
                "model_declaration",
                "active",
                "ONT/CONT",
            ], rows
            assert (
                rows[0][4] == rows[0][5] and "project_axiom" in rows[0][4]
            ), rows
            binding, publication = owner._published_binding, owner.readiness
            assert binding is not None and publication is not None
            tools = author(owner, image)
            stores = builder_stores(owner)
            store = stores.model
            opening, _, (read,) = formal_work_grants(owner.admission.scope)
            runtime_read = owner._adapter(opening)
            discovery = FormalWorkReader(
                runtime_read,
                runtime_read.open_read("runtime-formal-reader"),
                read,
            )
            triggers = owner.find_pending_formal_work(
                discovery, "before-model"
            )
            assert triggers == tuple(FormalTrigger), triggers
            config = read_project_config(
                store, binding, publication, "config-read"
            ).declarations
            assert (
                len(config) == 1
                and config[0].source.atom_ref == "AN-PC-1000@1"
            ), config
            declaration = config[0]
            assert (
                declaration.formal_declaration == rows[0][4]
                and declaration.viewpoint == "ONT/CONT"
            ), config
            admitted = ProjectConfigBuild(
                image,
                {declaration.source: "ProjectAxiomDeclaration"},
                root / "effective",
            )
            result, reply = owner.rebuild_ready_canon(
                stores,
                "config-build",
                blueprint,
                image.lean,
                compiler,
                project_config=admitted,
            )
            commit = result.model
            assert (
                commit.basis != commit.previous_basis
                and commit.package_receipt
            )
            assert (
                commit.basis
                == result.structure.model_basis
                == result.architecture.model_basis
            )
            assert (
                owner.readiness == reply.result
                and owner._projection.image == result.image
            )
            verify_rows(stores.architecture, result.structure)
            pending = owner.find_pending_formal_work(discovery, "after-model")
            if pending:
                unmatched = runtime_read.read_sql(
                    discovery.handle,
                    "unapplied-formal-hashes",
                    """
                  SELECT live.id, live.version, live.section
                  FROM atom_processor.mrt_current_hashes live
                  LEFT JOIN canon.ops_formal_spec_applied applied USING (id, section)
                  WHERE live.section IN ('access', 'contract', 'solution')
                    AND live.hash IS DISTINCT FROM applied.hash
                  ORDER BY live.id, live.section""",
                    context=read,
                )["data"]["rows"]
                raise AssertionError((pending, unmatched))
            applied = store.reader_adapter.read_sql(
                store.reader,
                "config-applied",
                """
              SELECT id, version, section, hash = sha256(?) FROM canon.ops_model_applied""",
                [declaration.formal_declaration],
                context=store.read,
            )["data"]["rows"]
            assert applied == [["AN-PC-1000", 1, "formal_claim", True]], (
                applied
            )
            assert (
                reply.result is not None
                and reply.result.staged == publication.staged
            ), reply
            assert (
                reply.result.layout
                and "Content.Project Axiom Text"
                in reply.result.layout.table_sql
            )
            added = (
                owner.admission.control_root
                / "AN-S-9102@1-draft-SWE-PROJECT_AXIOM--a-project-axiom.md"
            )
            added.write_text(CARRIER, encoding="utf-8")
            settled = publish_observed_edit(
                owner, "after-config", "g2", reply.result
            )
            assert settled.job.model_basis == commit.basis
            projected = adapter.read_sql(
                handle,
                "project-axiom",
                """
              SELECT "Content.Project Axiom Text" FROM atom_processor.mrt_atoms
              WHERE "Header.Identity.ID" = ?""",
                ["AN-S-9102"],
                context=grants.projection_read,
            )["data"]["rows"]
            assert projected == [
                ["Only this Project declares this Template."]
            ], projected
            credential = secrets.token_urlsafe(32)
            with start_services(
                owner,
                project_bindings=((owner, credential),),
                tools={owner.admission.scope.instance_id: tools},
            ) as (_, mcp):
                try:
                    saved = asyncio.run(
                        project_tool_trace(mcp, owner, credential)
                    )
                except Exception:
                    if tools.failure is not None:
                        raise tools.failure from None
                    raise
            tool_rows = adapter.read_sql(
                handle,
                "effective-tool-readback",
                """
              SELECT "Header.Directive.Template", "Content.Project Axiom Text"
              FROM atom_processor.mrt_atoms WHERE "Header.Identity.ID" = ?""",
                [saved],
                context=grants.projection_read,
            )["data"]["rows"]
            assert tool_rows == [
                ["project_axiom", "Checked under the effective Model."]
            ], tool_rows
            ready = owner.readiness
            assert ready is not None
            source = owner.admission.control_root / carrier.name
            source.write_text(
                HEADER.replace(
                    "status: active, version: 1", "status: active, version: 2"
                )
                + DECLARATION,
                encoding="utf-8",
            )
            publish_observed_edit(owner, "same-formal-hash", "g6", ready)
            versions = adapter.read_sql(
                handle,
                "revised-config",
                """
              SELECT CAST("Header.Revision.version" AS BIGINT) FROM atom_processor.mrt_atoms
              WHERE "Header.Identity.ID" = ?""",
                ["AN-PC-1000"],
                context=grants.projection_read,
            )["data"]["rows"]
            assert versions == [[2]], versions
            pending = owner.find_pending_formal_work(
                discovery, "revision-only"
            )
            assert pending == (), pending
            print(
                "PASS EP15: three initial triggers and none after the build or a revision-only edit"
            )
        finally:
            owner.stop()
    print(
        "PASS C211 → C217 → C213 changed Model → exact g1 refresh → C214/C215 → g2 → Project-only MCP g3–g5"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    names = ("model", "package", "lean", "formal_package", "rule_package")
    for name in ("binary", *names, "root", "studio", "blueprint"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    image = ImageBasis(
        *(getattr(args, name).resolve(strict=True) for name in names)
    )
    check(
        args.binary.resolve(strict=True),
        image,
        args.root.resolve(strict=True),
        args.studio.resolve(strict=True),
        args.blueprint.resolve(strict=True),
    )


if __name__ == "__main__":
    main()
