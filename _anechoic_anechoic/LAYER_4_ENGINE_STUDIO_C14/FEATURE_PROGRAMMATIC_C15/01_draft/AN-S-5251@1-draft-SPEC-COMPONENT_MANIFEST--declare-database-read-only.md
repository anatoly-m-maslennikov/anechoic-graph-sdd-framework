---
atom_family: SPEC
atom_id: AN-S-5251
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T00:14:00+00:00'
---
## Summary

Declare Database Adapter Library

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C112',
    name='Database Adapter Library',
    layer=0,
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'imports': [],
          'exports': {'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read.open_read': {'private': ['C45', 'C111', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.read.KernelReadError': {'private': ['C45', 'C111', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query']},
                      'FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub.KernelReadError': {'private': ['C91']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write.open_write': {'private': ['C45', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.write.KernelWriteError': {'private': ['C45', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility.DatabaseReader': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests', 'C15', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_ONLY']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility.KernelRead': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_WRITE/DATABASE_READ_WRITE__tests', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution', 'C15', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_ONLY']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility.KernelReadError': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_WRITE/DATABASE_READ_WRITE__tests', 'C15', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_ONLY']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility.KernelWrite': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_WRITE/DATABASE_READ_WRITE__tests', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution', 'C15', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_WRITE']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility.KernelWriteError': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_WRITE/DATABASE_READ_WRITE__tests', 'C15', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_WRITE']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility.current_project_catalog': {'private': ['C15', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_ONLY']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility.read_spec_page': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation', 'C15', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_ONLY']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility.stage_spec_batch': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation', 'C15', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DATABASE_READ_WRITE']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.framing.CAPTURE_PART_BYTES': {'private': ['C15', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/kernel_http_contract', 'C45', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']},
                      'FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.framing.capture_parts': {'private': ['C15', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/kernel_http_contract']}}},
 'io': {'client': []}}
```

## Query-only migration

The declared write and framing leaves record the existing implementation.
They are not the target C115 publication interface. Preserve them until the
Python owner and immutable-generation reader are verified. Then remove the
obsolete C115 bindings without granting a new query or write authority.
Keep unrelated Current and compatibility consumers valid during cutover.

The query-generation read handle admits C45 only for its named Check, Run
and Page operations. It cannot dispatch a save or a database write. The
credential and socket stay bound to the exact Runtime and Project. Keep the
existing C111 catalog handle separate. This is a target until the complete
owner, generation and public-route checks pass.

## Component Contract

Provide one in-process Database Adapter Library with no Runtime, server,
client identity or grant of its own. Keep package-wide exports closed.
The `read.open_read()` and `write.open_write()` leaf factories require an
exact Runtime binding and separately scoped credential. They return distinct
handles; no read/write mode argument or credential substitution is allowed.
The caller remains the calling Component. A factory choice grants no access.

C111 production imports the read factory and its specific read error. Its
read handle exposes committed catalog and exact Atom path lookup only. It may not
obtain or call a write handle. C45 may import both factories for its declared
basis and named publication, Workbench and save operations. C115 enforces
the independent caller, Runtime, Project, interface and operation grants.

Own the pure 64 KiB capture framing primitive and typed write implementation.
C15's compatibility helper imports only the declared framing symbols and
retains Current SQL staging functions. C45 may import the constant for its
allowance check. Keep low-level transport internal and no reverse import of
C15. Preserve the narrow C69 `read_spec_page` and `stage_spec_batch` legacy
exports or shims governed by AN-S-3045 and AN-S-3334, without a C115 grant
or generic factory. Preserve C91's read-error export and C59/C67 compatibility.

C45 uses the compatibility constructors for its admitted Current paths.
C69 uses only the two named Spec staging functions for C67. C111 tests
may import DatabaseReader within their declared scope.

C15's compatibility shims preserve the supported legacy paths. The legacy
read-error export and the leaf read error refer to the same class.
