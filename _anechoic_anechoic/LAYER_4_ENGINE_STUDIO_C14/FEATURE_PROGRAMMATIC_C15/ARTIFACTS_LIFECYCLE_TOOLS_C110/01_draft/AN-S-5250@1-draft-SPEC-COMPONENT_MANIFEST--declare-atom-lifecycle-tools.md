---
atom_family: SPEC
atom_id: AN-S-5250
container:
  component: C110
tier: 1
context:
  template: component_manifest
  lens: SPEC
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T00:14:00+00:00'
---
## Summary

Declare Atom Lifecycle Tools

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C111',
    name='Atom Lifecycle Tools',
    layer=0,
    lens_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'io': {'server': {
            'current_lifecycle_descriptors': {
                'transport': 'in_process',
                'entry': 'atom_lifecycle_tools__shared.descriptors'},
            'current_lifecycle_invoke': {
                'transport': 'in_process',
                'entry': 'atom_lifecycle_tools__shared.invoke_current'}},
        'client': [{'component': 'C115', 'interface': 'database_read'}]},
 'code': {'imports': ['DATABASE_ADAPTER.read.open_read',
                      'DATABASE_ADAPTER.read.KernelReadError',
                      'DATABASE_READ_ONLY.database_reader__pub.open_project_database',
                      'DATABASE_READ_ONLY.database_reader__pub.DatabaseReader',
                      'DATABASE_READ_ONLY.database_reader__pub',
                      'CS7',
                      'tool_http_contract.tool_http_contract__shared.tool_failure',
                      'runtime_contracts.model_runtime_client'],
          'exports': {
              'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.descriptors': {'private': ['C45', 'C91', 'C116', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/providers']},
              'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.invoke': {'private': ['C45', 'C91', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']},
              'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.invoke_sync': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']},
              'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.invoke_current': {'private': ['C116']}}}}
```

## Component Contract

Provide a host-neutral in-process Tool library. C116 invokes the Current
entry under C45's private lifecycle lease. In selected mode the C45
Project Backend invokes the library locally and supplies its catalog-only
credential. C116 receives no selected credential. It owns the
legacy argument adapter and the C75 validation call.

Create Update Atom creates, revises, copies, or edits one Draft. Change Atom Status moves one selected revision through an admitted transition and applies its replacement and containment effects.

Atom File Reader searches and reads admitted Project carriers. Atom File Writer stages and applies guarded changes and recovers interrupted moves. These L1 Adapters import only their own Package and declared libraries. Both L2 Tools import the L1 Atom File Reader and Atom File Writer directly.

Both Tools use the C112 Database Adapter Library's declared read leaf. The
Backend supplies the exact Runtime and Project binding and C111's own SELECT
credential. C111 reads only the committed catalog and exact Atom paths. It
cannot import, obtain or call a write handle. It validates file changes
through the existing guard. A source receipt identifies verified carriers
and paths. Projection publication has a separate receipt.
