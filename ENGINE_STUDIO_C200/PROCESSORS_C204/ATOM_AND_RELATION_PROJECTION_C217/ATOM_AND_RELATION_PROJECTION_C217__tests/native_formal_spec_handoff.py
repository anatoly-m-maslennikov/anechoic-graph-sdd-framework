"""Native C211 → C217 → C214 → C215 test using an admitted bootstrap Model."""

import argparse
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from native_canon_schema_process import grants as schema_grants
from native_project_chain_process import publish_observed_edit
from native_structure_handoff import ENDPOINT, extra_grants, open_store
from runtime_readiness_process import setup

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    BatchAdmissionContext,
)
from ENGINE_STUDIO_C200.LIBRARIES.schema_setup.declarations import (
    owner_catalog,
    reflect_views,
)
from ENGINE_STUDIO_C200.LIBRARIES.schema_setup.schema_setup__shared import (
    Declaration,
    OwnerSetup,
    prepare_owned_schema,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ARCHITECTURE_C215.local_lean_compiler import (
    LocalLeanCompiler,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ARCHITECTURE_C215.regular_formal_spec import (
    FormalSpecStore,
    publish_formal_spec,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.ATOM_AND_RELATION_PROJECTION_C217__tests.native_projection_fixture import (
    SPEC,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_STRUCTURE_C214.regular_structure import (
    StructureStore,
    publish_structure,
)

ENDPOINT_WITH_SPEC = (
    ENDPOINT.split("## Formal Access", 1)[0]
    + """## Formal Access

```lean
def access : Api.Access where
  calls := []
```

## Formal Contract

```lean
def inspect : endpoint_contract access where
  input := .call "inspect" Unit
  output := Reply (CallError Failure) Warning
  typed_errors := Reply.typed_errors (.invalid_input "Invalid request")
  side_effects := .none
  caller := .any_component
```

## Formal Solution

```lean
namespace Solution
@[endpoint] def inspect (_ : Unit) : Contract.inspect.output := { result := .success }
end Solution
```
"""
)


def architecture_grants(scope):
    opening, _, (setup,) = next(
        row
        for row in schema_grants(scope)
        if row[0].original_component == "C215"
    )
    publish = replace(
        setup,
        operation="publishToBeGraph",
        authority_ref="C215/publishToBeGraph",
    )
    ro = replace(
        opening, operation="open_read", authority_ref="C215/open_read"
    )
    read = replace(
        opening, operation="read_sql", authority_ref="C215/read_sql"
    )
    return (opening, "RW", (setup, publish)), (ro, "RO", (read,))


def all_grants(scope):
    return (*extra_grants(scope), *architecture_grants(scope))


def architecture_store(scope, adapter, *, draft_view=None):
    (opening, _, (setup, publish)), (read_open, _, (read,)) = (
        architecture_grants(scope)
    )
    assert isinstance(setup, BatchAdmissionContext) and isinstance(
        publish, BatchAdmissionContext
    )
    rw, ro = adapter(opening), adapter(read_open)
    writer, reader = (
        rw.open_write("architecture-writer"),
        ro.open_read("architecture-reader"),
    )
    catalog = owner_catalog(SPEC.parent, "C215", regular_canon=True)
    if draft_view is not None:
        catalog = reflect_views(
            SPEC.parent, catalog, (reviewed_view(draft_view),)
        )
    receipt = prepare_owned_schema(
        OwnerSetup(rw, writer, setup, catalog, catalog.basis), "C215"
    )
    assert (
        receipt.owner == "C215"
        and receipt.basis == catalog.basis
        and receipt.writer == writer
    )
    assert receipt.tables == catalog.tables and receipt.views == catalog.views
    assert receipt.transaction_id == "C215/schema" and receipt.commit_id
    if draft_view is not None:
        print(
            "PASS C215 reflected table/view catalog settled in one native owner transaction:",
            receipt.basis,
        )
    return FormalSpecStore(ro, reader, read, rw, writer, publish)


def verify_rows(store, predecessor, *, with_declared_access=False):
    actual = store.ro.read_sql(
        store.reader,
        "verify-formal-spec",
        """
    SELECT endpoint_id, model_basis, structure_basis, json_extract(spec, '$.calls')::VARCHAR,
           json_extract(spec, '$.has_solution')::BOOLEAN,
           json_extract(spec, '$.declared_imports')::VARCHAR,
           json_extract(spec, '$.declared_peer_access')::VARCHAR,
           (SELECT list(section ORDER BY section) FROM canon.ops_formal_spec_applied)
    FROM canon.mrt_formal_spec
    """,
        context=store.read,
    )["data"]["rows"]
    imports = '[["db_adapter","ro"]]' if with_declared_access else "[]"
    peers = '[["C14","inspect"]]' if with_declared_access else "[]"
    assert actual == [
        [
            "EP91",
            predecessor.model_basis,
            predecessor.structure_basis,
            "[]",
            True,
            imports,
            peers,
            ["access", "contract", "solution"],
        ]
    ], actual


def reviewed_view(draft):
    raw = draft.read_bytes()
    assert (
        sha256(raw).hexdigest()
        == "c234d5027da2b163738bb97916f992b5c3c62fc29838bc3b2ba7b966ac2b4f4a"
    )
    ddl = (
        raw.decode()
        .split("## Formal DDL\n\n```sql\n", 1)[1]
        .removesuffix("```\n")
        .strip()
    )
    return Declaration(
        "AN-S-5918@1", "C215", "canon.v_checked_endpoint_spec", ddl, ""
    )


def view_rows(store, invocation):
    assert store.reader.mode == "RO"
    return store.ro.read_sql(
        store.reader,
        invocation,
        """
      SELECT endpoint_id, model_basis, structure_basis, formal_contract,
             declared_imports::VARCHAR, declared_peer_access::VARCHAR
      FROM canon.v_checked_endpoint_spec""",
        context=store.read,
    )["data"]["rows"]


def verify_view(store, trace, predecessor, source):
    contract = source.split("## Formal Contract\n\n```lean\n", 1)[1].split(
        "\n```", 1
    )[0]
    actual = view_rows(store, trace)
    assert actual == [
        [
            "EP91",
            predecessor.model_basis,
            predecessor.structure_basis,
            contract,
            '[["db_adapter","ro"]]',
            '[["C14","inspect"]]',
        ]
    ], actual


def verify_structure_change(
    owner, source_path, source, initial, stores, predecessor, compiler
):
    structure, architecture = stores
    revised = source.replace(
        '"flow":"background"', '"flow":"service"'
    ).replace(
        "def inspect : endpoint_contract",
        "-- Checked after the Structure change.\ndef inspect : endpoint_contract",
    )
    source_path.write_text(revised, encoding="utf-8")
    publication = publish_observed_edit(owner, "endpoint-flow", "g2", initial)
    assert publication.staged.request.generation == "g2"
    current = publish_structure(
        structure, "second", publication.job.model_basis
    )
    assert (
        current.commit_id != predecessor.commit_id
        and current.structure_basis != predecessor.structure_basis
    )
    assert current.model_basis == predecessor.model_basis
    verify_rows(architecture, predecessor, with_declared_access=True)
    assert view_rows(architecture, "draft-view-during-structure-handoff") == []
    checked = publish_formal_spec(architecture, "second", current, compiler)
    assert (
        checked.commit_id
        and checked.structure_basis == current.structure_basis
    )
    verify_view(
        architecture, "draft-view-after-structure-handoff", current, revised
    )
    print(
        "PASS C215 Draft RO view across native g2 Structure commit:",
        predecessor.structure_basis,
        "→",
        current.structure_basis,
    )


def check(binary, image, carriers, *, draft_view=None):
    with TemporaryDirectory(
        prefix="c215-native-handoff-", dir="/tmp"
    ) as scratch:
        root = Path(scratch).resolve()
        endpoint = ENDPOINT_WITH_SPEC.replace(
            "  calls := []",
            '  imports := [.db_adapter .ro]\n  calls := [⟨"C14", "inspect"⟩]',
        )
        path = root / "AN-S-9001-SWE-DECLARED_PACKAGE--inspect.md"
        path.write_text(endpoint, encoding="utf-8")
        declaration, studio = carriers
        owner, _, _ = setup(
            binary,
            root,
            image,
            "ready",
            declaration,
            (studio, path),
            extra_grants=all_grants,
        )
        try:
            started = owner.start_with_projection("fresh", "first", "g1")
            initial = owner.readiness
            assert initial is not None, started
            scope, adapter = owner.admission.scope, owner._adapter
            structure = open_store(
                scope, adapter, "C214", "compileStructure", StructureStore
            )
            predecessor = publish_structure(
                structure, "first", initial.job.model_basis
            )
            store = architecture_store(scope, adapter, draft_view=draft_view)
            if draft_view is not None:
                assert view_rows(store, "draft-view-before-publication") == []
            compiler = LocalLeanCompiler(
                image.lean,
                root / "compiler",
                SPEC.parent / "_SPEC/FORMAL_LEAN/policy-library",
            )
            receipt = publish_formal_spec(
                store, "first", predecessor, compiler
            )
            assert (
                receipt.commit_id
                and receipt.connection_id == store.writer.connection_id
            )
            verify_rows(store, predecessor, with_declared_access=True)
            print(
                "PASS native C214 → C215: checked EP91, exact declared access distinct from calls, and applied hashes"
            )
            if draft_view is not None:
                verify_view(
                    store,
                    "draft-view-after-publication",
                    predecessor,
                    endpoint,
                )
                verify_structure_change(
                    owner,
                    owner.admission.control_root / path.name,
                    endpoint,
                    initial,
                    (structure, store),
                    predecessor,
                    compiler,
                )
        finally:
            owner.stop()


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
        "--draft-view",
        type=Path,
        help="Review the exact C215 Draft on a disposable DB",
    )
    args = parser.parse_args()
    names = ("model", "package", "lean", "formal_package", "rule_package")
    image = ImageBasis(
        *(getattr(args, name).resolve(strict=True) for name in names)
    )
    check(
        args.binary.resolve(strict=True),
        image,
        (args.root, args.studio),
        draft_view=args.draft_view,
    )
