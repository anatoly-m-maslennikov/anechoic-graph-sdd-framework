"""Native C211 → C217 → C214 → C215 test using an admitted bootstrap Model."""

import argparse
from dataclasses import replace
from pathlib import Path

from native_canon_schema_process import grants as schema_grants
from native_structure_handoff import ENDPOINT, extra_grants, open_store, stage_chain
from runtime_readiness_process import ImageBasis

from LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.DATABASE_ADAPTER._c209 import (
    BatchAdmissionContext,
)
from LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.LIBRARIES.schema_setup import (
    OwnerSetup,
    prepare_owned_schema,
)
from LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.LIBRARIES.schema_setup.declarations import (
    owner_catalog,
)
from LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.PROCESSORS_C204.ARCHITECTURE_C215.local_lean_compiler import (
    LocalLeanCompiler,
)
from LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.PROCESSORS_C204.ARCHITECTURE_C215.regular_formal_spec import (
    FormalSpecStore,
    publish_formal_spec,
)
from LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.PROCESSORS_C204.ATOM_AND_RELATION_PROJECTION_C217.tests.native_projection_fixture import (
    SPEC,
    native_projection_project,
)
from LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.PROCESSORS_C204.PROJECT_STRUCTURE_C214.regular_structure import (
    StructureStore,
    publish_structure,
)

ENDPOINT_WITH_SPEC = ENDPOINT.split('## Formal Access', 1)[0] + '''## Formal Access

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
'''


def architecture_grants(scope):
    opening, _, (setup,) = next(row for row in schema_grants(scope) if row[0].original_component == 'C215')
    publish = replace(setup, operation='publishToBeGraph', authority_ref='C215/publishToBeGraph')
    ro = replace(opening, operation='open_read', authority_ref='C215/open_read')
    read = replace(opening, operation='read_sql', authority_ref='C215/read_sql')
    return (opening, 'RW', (setup, publish)), (ro, 'RO', (read,))


def all_grants(scope):
    return (*extra_grants(scope), *architecture_grants(scope))


def architecture_store(scope, adapter):
    (opening, _, (setup, publish)), (read_open, _, (read,)) = architecture_grants(scope)
    assert isinstance(setup, BatchAdmissionContext) and isinstance(publish, BatchAdmissionContext)
    rw, ro = adapter(opening), adapter(read_open)
    writer, reader = rw.open_write('architecture-writer'), ro.open_read('architecture-reader')
    catalog = owner_catalog(SPEC.parent, 'C215', regular_canon=True)
    prepare_owned_schema(OwnerSetup(rw, writer, setup, catalog, catalog.basis), 'C215')
    return FormalSpecStore(ro, reader, read, rw, writer, publish)


def verify_rows(store, predecessor):
    actual = store.ro.read_sql(store.reader, 'verify-formal-spec', '''
    SELECT endpoint_id, model_basis, structure_basis, json_extract(spec, '$.calls')::VARCHAR,
           json_extract(spec, '$.has_solution')::BOOLEAN,
           (SELECT list(section ORDER BY section) FROM canon.ops_formal_spec_applied)
    FROM canon.mrt_formal_spec
    ''', context=store.read)['data']['rows']
    assert actual == [['EP91', predecessor.model_basis, predecessor.structure_basis, '[]', True,
                       ['access', 'contract', 'identity', 'solution']]], actual


def check(binary, image, carriers):
    with native_projection_project(binary, image.model, extra_grants=all_grants) as (
            root, scope, _, grants, adapter):
        stage_chain(root, scope, grants, adapter, carriers, image, endpoint=ENDPOINT_WITH_SPEC)
        structure = open_store(scope, adapter, 'C214', 'compileStructure', StructureStore)
        predecessor = publish_structure(structure, 'first', image.verify().basis)
        store = architecture_store(scope, adapter)
        compiler = LocalLeanCompiler(image.lean, root / 'compiler', SPEC.parent / '_SPEC/FORMAL_LEAN/policy-library')
        receipt = publish_formal_spec(store, 'first', predecessor, compiler)
        assert receipt.commit_id and receipt.connection_id == store.writer.connection_id
        verify_rows(store, predecessor)
        print('PASS native C214 → C215: real Lean checked EP91 and published its Formal Spec plus applied hashes')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('binary', 'model', 'package', 'lean', 'formal_package', 'rule_package', 'root', 'studio'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    names = ('model', 'package', 'lean', 'formal_package', 'rule_package')
    image = ImageBasis(*(getattr(args, name).resolve(strict=True) for name in names))
    check(args.binary.resolve(strict=True), image, (args.root, args.studio))
