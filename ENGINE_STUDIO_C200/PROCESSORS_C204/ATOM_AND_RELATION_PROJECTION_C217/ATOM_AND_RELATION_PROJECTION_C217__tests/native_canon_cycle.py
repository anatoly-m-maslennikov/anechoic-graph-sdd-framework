"""Joined extension-free Project cycle using one native database and one watcher."""

import argparse
import json
from dataclasses import replace
from pathlib import Path
from time import monotonic

from native_formal_spec_handoff import (
    ENDPOINT_WITH_SPEC,
    all_grants,
    architecture_store,
    verify_rows,
)
from native_projection_process import read
from native_structure_handoff import live_chain, open_store

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.canon_rebuild import (
    CanonStores,
    rebuild_canon,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.runtime_staging_process import (
    ObservedWatcher,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ARCHITECTURE_C215.local_lean_compiler import (
    LocalLeanCompiler,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.ATOM_AND_RELATION_PROJECTION_C217__tests.native_projection_fixture import (
    SPEC,
    native_projection_project,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
    ProjectionJob,
    publish_atoms_and_relations,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_MODEL_C213.regular_model import (
    ModelStore,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_STRUCTURE_C214.regular_structure import (
    StructureStore,
)


def watcher(project, control, *, watch_root_files=False):
    observer = ObservedWatcher(project, control)
    observer._watch_root_files = watch_root_files
    return observer


def publish_edit(owner, binding, prior, image, attempt, generation, basis):
    deadline = monotonic() + 8
    staged = None
    while monotonic() < deadline:
        reply = owner.poll(attempt, generation, timeout=0.15)
        if reply is not None:
            assert reply.result is not None, reply
            staged = reply.result
            break
    assert staged is not None and not staged.format_issues, staged
    assert (
        staged.request.previous_generation == prior.staged.request.generation
    )
    assert (
        staged.request.generation == generation
        and staged.database_commit.commit_id
        != prior.staged.database_commit.commit_id
    )
    job = ProjectionJob(
        attempt, prior.job.manifest, prior.job.bootstrap_version, basis
    )
    request = replace(
        binding, confirmed_foreground=staged, prior_publication=prior
    )
    projected = publish_atoms_and_relations(request, job, staged, image)
    assert projected.result is not None, projected
    assert (
        projected.result.database_commit.commit_id
        != prior.database_commit.commit_id
    )
    assert (
        projected.result.database_commit.connection_id
        == binding.writer.connection_id
    )
    return projected.result


def assert_endpoint(binding, versions, marker):
    staged = read(
        binding,
        """SELECT valid_from, valid_until, content::VARCHAR
      FROM anechoic_loader.stg_atoms WHERE filename = 'AN-S-9001-SWE-DECLARED_PACKAGE--inspect.md'
      ORDER BY valid_from""",
    )
    published = read(
        binding,
        """SELECT "Content.Purpose", "Content.Formal Solution" FROM atom_processor.mrt_atoms
      WHERE "Header.Identity.ID" = 'AN-S-9001' """,
    )
    assert [row[:2] for row in staged] == [
        [version, version + 1 if version < versions else None]
        for version in range(1, versions + 1)
    ], staged
    ((purpose, solution),) = published
    retained = json.loads(staged[-1][2])
    assert marker in purpose and (purpose, solution) == (
        retained["Purpose"],
        retained["Formal Solution"],
    )


def rebuild(scope, adapter, root, binding, prior, image, blueprint):
    stores = CanonStores(
        open_store(scope, adapter, "C213", "build_model", ModelStore),
        open_store(scope, adapter, "C214", "compileStructure", StructureStore),
        architecture_store(scope, adapter),
    )
    compiler = LocalLeanCompiler(
        image.lean,
        root / "compiler",
        SPEC.parent / "_SPEC/FORMAL_LEAN/policy-library",
    )
    current = replace(binding, confirmed_foreground=prior.staged)
    rebuilt = rebuild_canon(
        stores, current, prior, "canon", blueprint, image, compiler
    )
    model, structure, architecture = (
        rebuilt.model,
        rebuilt.structure,
        rebuilt.architecture,
    )
    assert all((model.commit_id, structure.commit_id, architecture.commit_id))
    assert (
        len({model.commit_id, structure.commit_id, architecture.commit_id})
        == 3
    )
    assert (
        architecture.model_basis == model.basis
        and architecture.structure_basis == structure.structure_basis
    )
    verify_rows(stores.architecture, structure)
    return rebuilt


def assert_refresh(canon):
    prior = canon.projection
    refreshed = canon.refresh.result
    assert refreshed is not None, canon.refresh
    assert (
        refreshed.staged == prior.staged
        and refreshed.job.model_basis == canon.model.basis
    )
    assert (
        refreshed.database_commit.connection_id
        == prior.database_commit.connection_id
    )
    assert (
        refreshed.database_commit.commit_id != prior.database_commit.commit_id
    )
    return refreshed


def check(binary, image, carriers, blueprint):
    with (
        native_projection_project(
            binary, image.model, extra_grants=all_grants
        ) as (root, scope, _, grants, adapter),
        live_chain(
            root,
            scope,
            grants,
            adapter,
            carriers,
            image,
            ENDPOINT_WITH_SPEC,
            watcher,
        ) as (owner, binding, bootstrap, endpoint),
    ):
        marker = "Exercise the native Structure handoff"
        assert_endpoint(binding, 1, marker)
        regular = ENDPOINT_WITH_SPEC.replace(
            marker, "Regular edit before Canon"
        )
        endpoint.write_text(regular, encoding="utf-8")
        basis = bootstrap.job.model_basis
        before = publish_edit(
            owner, binding, bootstrap, image, "pre-canon", "g2", basis
        )
        assert_endpoint(binding, 2, "Regular edit before Canon")
        print(
            "PASS initial and regular generations committed on the bootstrap Model",
            flush=True,
        )
        rebuilt = rebuild(
            scope, adapter, root, binding, before, image, blueprint
        )
        refreshed = assert_refresh(rebuilt)
        assert_endpoint(binding, 2, "Regular edit before Canon")
        print(
            "PASS MRT refreshed from exact g2 before Structure and Formal Spec, without another C211 load",
            flush=True,
        )
        endpoint.write_text(
            regular.replace(
                "Regular edit before Canon", "Regular edit after Canon"
            ),
            encoding="utf-8",
        )
        after = publish_edit(
            owner,
            binding,
            refreshed,
            image,
            "post-canon",
            "g3",
            rebuilt.model.basis,
        )
        assert after.job.model_basis == rebuilt.architecture.model_basis
        assert_endpoint(binding, 3, "Regular edit after Canon")
        print(
            "PASS rebuilt Model → Structure → Architecture → g3 MRT on one native Project DB",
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
    names = ("model", "package", "lean", "formal_package", "rule_package")
    image = ImageBasis(
        *(getattr(args, name).resolve(strict=True) for name in names)
    )
    check(
        args.binary.resolve(strict=True),
        image,
        (args.root, args.studio),
        args.blueprint.resolve(strict=True),
    )
