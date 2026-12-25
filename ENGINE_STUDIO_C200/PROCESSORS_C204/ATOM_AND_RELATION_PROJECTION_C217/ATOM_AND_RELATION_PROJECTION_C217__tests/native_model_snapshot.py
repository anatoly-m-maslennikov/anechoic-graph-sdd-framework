"""Native C213 write-guard controls; the verified image supplies compiler output only."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

from native_canon_cycle import (
    assert_endpoint,
    publish_edit,
    rebuild,
    refresh_after_canon,
    watcher,
)
from native_formal_spec_handoff import ENDPOINT_WITH_SPEC, all_grants
from native_projection_process import read
from native_structure_handoff import live_chain, open_store
from verify_local import compile_local_canon

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    DatabaseCallError,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ARCHITECTURE_C215.local_lean_compiler import (
    LocalLeanCompiler,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ARCHITECTURE_C215.regular_formal_spec import (
    declaration,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.ATOM_AND_RELATION_PROJECTION_C217__tests.native_projection_fixture import (
    SPEC,
    native_projection_project,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.publish_atoms_and_relations__shared import (
    ImageBasis,
)
from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_MODEL_C213 import (
    regular_model,
)
from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._capture import (
    _parse,
)
from ENGINE_STUDIO_C200.SOURCE_LOADERS_C203.ANECHOIC_LOADER_C211.load_anechoic._types import (
    StagedAtom,
)


def file_declaration(path):
    parsed = _parse(path.read_bytes(), str(path))
    assert (
        isinstance(parsed, StagedAtom)
        and isinstance(parsed.header, dict)
        and isinstance(parsed.content, dict)
    )
    row = {
        key: parsed.content.get(section)
        for key, section in (
            ("formal_identity", "Formal Identity"),
            ("formal_endpoints", "Formal Endpoints"),
            ("formal_access", "Formal Access"),
            ("formal_contract", "Formal Contract"),
            ("formal_solution", "Formal Solution"),
        )
    }
    return declaration(
        {
            **row,
            "source": str(path),
            "template": parsed.header["context"]["template"],
        }
    )


def verify_file_parity(root, image, binding, paths):
    compiler = LocalLeanCompiler(
        image.lean,
        root / "file-mode",
        SPEC.parent / "_SPEC/FORMAL_LEAN/policy-library",
    )
    raw = image.model.read_text(encoding="utf-8")
    snapshot = {
        "declarations": [file_declaration(path) for path in paths],
        "exports": [],
    }
    structure, specs, warnings, _ = compile_local_canon(
        raw, snapshot, compiler
    )
    assert not any(warnings), warnings
    assert read(binding, "SELECT model::VARCHAR FROM canon.mrt_model") == [
        [raw]
    ]
    ((published_project,),) = read(
        binding, "SELECT identity::VARCHAR FROM canon.mrt_project"
    )
    assert json.loads(published_project) == structure["project"]
    for field, sql in (
        (
            "components",
            "SELECT id, identity::VARCHAR FROM canon.mrt_components",
        ),
        ("endpoints", "SELECT id, identity::VARCHAR FROM canon.mrt_endpoints"),
    ):
        assert {
            key: json.loads(value) for key, value in read(binding, sql)
        } == structure[field]
    actual = read(
        binding, "SELECT endpoint_id, spec::VARCHAR FROM canon.mrt_formal_spec"
    )
    assert {key: json.loads(value) for key, value in actual} == specs
    print(
        "PASS file/DB parity for the paired Model, Structure and checked Formal Spec"
    )


def state(store):
    return store.reader_adapter.read_sql(
        store.reader,
        "model-state",
        """
    SELECT (SELECT list(basis) FROM canon.mrt_model),
           (SELECT list(id ORDER BY id) FROM canon.mrt_resolved_templates),
           (SELECT count(*) FROM canon.ops_model_applied)
    """,
        context=store.read,
    )["data"]["rows"]


def check(binary, image, carriers):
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
        ) as (owner, projection, boot, endpoint),
    ):
        store = open_store(
            scope, adapter, "C213", "build_model", regular_model.ModelStore
        )
        basis = boot.job.model_basis
        initial = state(store)
        raw = image.model.read_text(encoding="utf-8")
        artifact = (raw, json.loads(raw)["templates"])

        intervening = []

        def intervening_edit(*_):
            endpoint.write_text(
                ENDPOINT_WITH_SPEC.replace(
                    "Exercise the native Structure handoff",
                    "Edited while C213 compiled",
                ),
                encoding="utf-8",
            )
            intervening.append(
                publish_edit(
                    owner, projection, boot, image, "intervening", "g2", basis
                )
            )
            return artifact

        with patch.object(
            regular_model, "compiled_publication", side_effect=intervening_edit
        ):
            try:
                regular_model.publish_model(
                    store, "stale", basis, root, image.lean
                )
            except DatabaseCallError as error:
                assert (
                    error.code == "transaction_aborted"
                    and error.reply["error"]["statement_index"] == 0
                ), error.reply
            else:
                raise AssertionError(
                    "C213 published after the projected Atom snapshot changed"
                )
        assert state(store) == initial
        print(
            "PASS C213 rejected an intervening C217 commit without changing Model or Templates"
        )
        with patch.object(
            regular_model, "compiled_publication", return_value=artifact
        ):
            canon = rebuild(
                scope, adapter, root, projection, intervening[0], image, root
            )
        assert canon.model.basis == basis and state(store) == initial
        refreshed = refresh_after_canon(projection, canon, image)
        assert_endpoint(projection, 2, "Edited while C213 compiled")
        print(
            "PASS C217 refreshed the retained g2 after Canon without another stage commit",
            flush=True,
        )
        marker = "Published after the rebuild handoff"
        endpoint.write_text(
            ENDPOINT_WITH_SPEC.replace(
                "Exercise the native Structure handoff", marker
            ),
            encoding="utf-8",
        )
        publish_edit(
            owner,
            projection,
            refreshed,
            image,
            "after-guard",
            "g3",
            canon.model.basis,
        )
        assert_endpoint(projection, 3, marker)
        print(
            "PASS Runtime C213 → C214 → C215 → g3; C213 compiler output fixture only"
        )
        assert projection.project_declaration is not None
        verify_file_parity(
            root,
            image,
            projection,
            (
                Path(projection.project_declaration),
                endpoint.parent / carriers[1].name,
                endpoint,
            ),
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
    names = ("model", "package", "lean", "formal_package", "rule_package")
    image = ImageBasis(
        *(getattr(args, name).resolve(strict=True) for name in names)
    )
    check(args.binary.resolve(strict=True), image, (args.root, args.studio))
