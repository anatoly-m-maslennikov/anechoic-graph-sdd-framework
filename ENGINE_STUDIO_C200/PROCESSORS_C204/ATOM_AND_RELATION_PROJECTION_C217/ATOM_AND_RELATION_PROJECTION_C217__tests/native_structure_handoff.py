"""Native C217 → C213 → C214 build on a fresh Project DB."""

import argparse
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

from native_projection_process import projection_binding

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.project_staging_runtime import (
    ProjectStagingBinding,
    ProjectStagingRuntime,
)
from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    BatchAdmissionContext,
)
from ENGINE_STUDIO_C200.LIBRARIES.schema_setup.declarations import (
    owner_catalog,
)
from ENGINE_STUDIO_C200.LIBRARIES.schema_setup.schema_setup__shared import (
    OwnerSetup,
    prepare_owned_schema,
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
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_MODEL_C213 import (
    regular_model,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_STRUCTURE_C214 import (
    regular_structure,
)

ENDPOINT = """---
atom_family: SPEC
atom_id: AN-S-9001
container:
  component: C14
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: active
  version: 1
---

## Summary

Scoped Endpoint

## Purpose

Exercise the native Structure handoff without evaluating the authored sections.

## Formal Identity

```lean
import Lean

open Lean

def endpointIdentity : Lean.Json := json% {"id":"EP91","owner":"C14","name":"inspect","flow":"background"}
```

## Formal Access

```lean
-- Kept as authored input for C215, not executed by C214.
```

## Formal Contract

```lean
-- A subsequent C215 test must supply an actual checked Contract.
```

## Formal Solution

```lean
-- This fixture is only a Structure test.
```
"""


def builder_grants(scope, owner, operation):
    from native_canon_schema_process import grants

    opening, _, (setup,) = next(
        row for row in grants(scope) if row[0].original_component == owner
    )
    publish = replace(
        setup, operation=operation, authority_ref=f"{owner}/{operation}"
    )
    ro = replace(
        opening, operation="open_read", authority_ref=f"{owner}/open_read"
    )
    read = replace(
        opening, operation="read_sql", authority_ref=f"{owner}/read_sql"
    )
    return (opening, "RW", (setup, publish)), (ro, "RO", (read,))


def extra_grants(scope):
    return (
        *builder_grants(scope, "C213", "build_model"),
        *builder_grants(scope, "C214", "compileStructure"),
    )


@contextmanager
def live_chain(
    root,
    scope,
    grants,
    adapter,
    carriers,
    image,
    endpoint=ENDPOINT,
    watcher_factory=None,
):
    project = root / "project"
    control = project / "atoms"
    control.mkdir(parents=True)
    declaration, studio = carriers
    exact = project / declaration.name
    exact.write_bytes(declaration.read_bytes())
    (control / studio.name).write_bytes(studio.read_bytes())
    endpoint_path = control / "AN-S-9001-SWE-DECLARED_PACKAGE--inspect.md"
    endpoint_path.write_text(endpoint, encoding="utf-8")
    loader = adapter(grants.writer)
    binding = ProjectStagingBinding(
        project,
        control,
        scope,
        loader,
        loader.open_write("stage"),
        grants.statement,
        grants.batch,
        project_declaration=exact,
    )
    options = (
        {}
        if watcher_factory is None
        else {"_watcher_factory": watcher_factory}
    )
    owner = ProjectStagingRuntime(binding, **options)
    try:
        staged = owner.start("first", "g1").result
        assert staged and not staged.format_issues, staged
        projection = projection_binding(
            root / "project.duckdb", (binding, staged), grants, adapter
        )
        job = ProjectionJob(
            "first", "admitted", "image-1", image.verify().basis
        )
        projection = replace(projection, project_declaration=str(exact))
        result = publish_atoms_and_relations(projection, job, staged, image)
        assert result.result is not None, result
        yield owner, projection, result.result, endpoint_path
    finally:
        owner.stop()


def stage_chain(
    root, scope, grants, adapter, carriers, image, endpoint=ENDPOINT
):
    with live_chain(root, scope, grants, adapter, carriers, image, endpoint):
        pass


def open_store(scope, adapter, owner, operation, store_type):
    (opening, _, (setup, publish)), (read_open, _, (read,)) = builder_grants(
        scope, owner, operation
    )
    assert isinstance(setup, BatchAdmissionContext) and isinstance(
        publish, BatchAdmissionContext
    )
    rw, ro = adapter(opening), adapter(read_open)
    writer, reader = (
        rw.open_write(f"{owner}/writer"),
        ro.open_read(f"{owner}/reader"),
    )
    catalog = owner_catalog(SPEC.parent, owner, regular_canon=True)
    prepare_owned_schema(
        OwnerSetup(rw, writer, setup, catalog, catalog.basis), owner
    )
    return store_type(ro, reader, read, rw, writer, publish)


def state(store):
    result = store.reader_adapter.read_sql(
        store.reader,
        "verify-structure",
        """
    SELECT (SELECT list(basis) FROM canon.mrt_project), (SELECT list(id) FROM canon.mrt_components),
           (SELECT list(id) FROM canon.mrt_endpoints), (SELECT count(*) FROM canon.ops_structure_applied)
    """,
        context=store.read,
    )
    return result["data"]["rows"][0]


def check(binary, image, carriers, blueprint):
    with native_projection_project(
        binary, image.model, extra_grants=extra_grants
    ) as (root, scope, _, grants, adapter):
        stage_chain(root, scope, grants, adapter, carriers, image)
        basis = image.verify().basis
        model = open_store(
            scope, adapter, "C213", "build_model", regular_model.ModelStore
        )
        rebuilt = regular_model.publish_model(
            model, "first", basis, blueprint, image.lean
        )
        assert rebuilt.basis == basis and rebuilt.commit_id
        print(
            "PASS C213 recompiled the extension-free Project Model and committed it with Templates",
            flush=True,
        )
        store = open_store(
            scope,
            adapter,
            "C214",
            "compileStructure",
            regular_structure.StructureStore,
        )
        receipt = regular_structure.publish_structure(
            store, "first", rebuilt.basis
        )
        assert (
            receipt.model_basis == rebuilt.basis
            and receipt.commit_id != rebuilt.commit_id
        )
        assert state(store) == [
            [receipt.structure_basis],
            ["C14"],
            ["EP91"],
            3,
        ]
    print(
        "PASS C214 compiled and committed native Structure plus applied hashes"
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
