"""Run the happy-path Canon rebuild and watcher edit in one native Runtime."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch

from native_canon_cycle import assert_endpoint
from native_formal_spec_handoff import (
    ENDPOINT_WITH_SPEC,
    all_grants,
    architecture_store,
    verify_rows,
)
from native_project_chain_process import publish_observed_edit
from native_structure_handoff import open_store
from runtime_readiness_process import setup

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201 import (
    canon_rebuild,
)
from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.canon_rebuild import (
    CanonStores,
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
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_MODEL_C213 import (
    regular_model,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_STRUCTURE_C214.regular_structure import (
    StructureStore,
)


def builder_stores(owner):
    scope, adapter = owner.admission.scope, owner._adapter
    return CanonStores(
        open_store(
            scope, adapter, "C213", "build_model", regular_model.ModelStore
        ),
        open_store(scope, adapter, "C214", "compileStructure", StructureStore),
        architecture_store(scope, adapter),
    )


def check(binary, image, carriers, root, compiler, blueprint):
    root.mkdir(mode=0o700)
    endpoint = root / "AN-S-9001-SWE-DECLARED_PACKAGE--inspect.md"
    endpoint.write_text(ENDPOINT_WITH_SPEC, encoding="utf-8")
    declaration, studio = carriers
    owner, _, _ = setup(
        binary,
        root,
        image,
        "ready",
        declaration,
        (studio, endpoint),
        extra_grants=all_grants,
    )
    try:
        verify_cycle(owner, endpoint.name, image, compiler, blueprint)
    finally:
        owner.stop()


def readback(owner, generations, marker):
    binding = owner._published_binding
    assert binding is not None
    assert_endpoint(binding, generations, marker)


def phase_done(name, started):
    now = monotonic()
    print(f"TIMING {name}: {now - started:.2f}s", flush=True)
    return now


def verify_cycle(owner, filename, image, compiler, blueprint):
    started = monotonic()
    start = owner.start_with_projection("fresh", "first", "g1")
    assert start.projection_reply and start.projection_reply.result, start
    first = start.projection_reply.result
    active = owner.admission.control_root / filename
    marker = "Exercise the native Structure handoff"
    readback(owner, 1, marker)
    started = phase_done("fresh bootstrap and g1", started)
    active.write_text(
        ENDPOINT_WITH_SPEC.replace(marker, "Regular edit"), encoding="utf-8"
    )
    regular = publish_observed_edit(owner, "edit", "g2", first)
    readback(owner, 2, "Regular edit")
    started = phase_done("g2 watcher, stage, project", started)
    stores = builder_stores(owner)
    with patch.object(
        canon_rebuild,
        "publish_structure",
        wraps=canon_rebuild.publish_structure,
    ) as structure_call:

        def check_refresh(*args, **kwargs):
            reply = publish(*args, **kwargs)
            assert (
                reply.result is not None
                and reply.result.staged == regular.staged
            ), reply
            assert owner.readiness is None and structure_call.call_count == 0
            return reply

        publish = canon_rebuild.publish_atoms_and_relations
        with patch.object(
            canon_rebuild,
            "publish_atoms_and_relations",
            side_effect=check_refresh,
        ) as refresh_call:
            result, refresh = owner.rebuild_ready_canon(
                stores,
                "build",
                blueprint,
                image.lean,
                compiler,
                reuse_canonical_imports=True,
            )
        refresh_call.assert_called_once()
        structure_call.assert_called_once()
    assert result.projection == regular
    commits = (
        result.model.commit_id,
        result.structure.commit_id,
        result.architecture.commit_id,
    )
    assert all(commits) and len(set(commits)) == 3
    verify_rows(stores.architecture, result.structure)
    refreshed = refresh.result
    assert refreshed is not None and owner.readiness == refreshed
    assert (
        refreshed.staged == regular.staged
        and refreshed.database_commit != regular.database_commit
    )
    assert (
        refreshed.job.model_basis
        == result.model.basis
        == result.architecture.model_basis
    )
    readback(owner, 2, "Regular edit")
    started = phase_done(
        "builder setup, Canon rebuild and g2 refresh", started
    )
    active.write_text(
        ENDPOINT_WITH_SPEC.replace(marker, "Next edit"), encoding="utf-8"
    )
    after = publish_observed_edit(owner, "next", "g3", refreshed)
    readback(owner, 3, "Next edit")
    phase_done("g3 watcher, stage, project", started)
    print("PASS C213 → C214 → C215 commits:", *commits, flush=True)
    print(
        "PASS native g1/g2 → exact g2 refresh → g3; final Model basis:",
        after.job.model_basis,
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
    ):
        parser.add_argument(name, type=Path)
    parser.add_argument(
        "--blueprint",
        type=Path,
        required=True,
        help="pinned Canonical Blueprint for the C213 rebuild",
    )
    args = parser.parse_args()
    names = ("model", "package", "lean", "formal_package", "rule_package")
    image = ImageBasis(
        *(getattr(args, name).resolve(strict=True) for name in names)
    )
    with TemporaryDirectory(
        prefix="runtime-canon-test-", dir="/tmp"
    ) as scratch:
        base = Path(scratch).resolve()
        started = monotonic()
        compiler = LocalLeanCompiler(
            image.lean,
            base / "compiler",
            SPEC.parent / "_SPEC/FORMAL_LEAN/policy-library",
        )
        phase_done("C215 compiler setup", started)
        check(
            args.binary.resolve(strict=True),
            image,
            (args.root, args.studio),
            base / "project",
            compiler,
            args.blueprint.resolve(strict=True),
        )
