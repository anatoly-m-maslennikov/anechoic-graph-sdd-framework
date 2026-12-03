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
  updated_at: '2026-12-03T01:00:04+00:00'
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
                      'DATABASE_ADAPTER.compatibility.DatabaseReader',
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

Provide a host-neutral in-process Tool library. C116 uses the declared
Current descriptor and invocation interfaces. It holds C45's private
lifecycle lease during a Current invocation. In selected mode, the C45
Project Backend invokes the library locally with C111's own catalog-only
credential. C111 owns legacy argument translation and the C75 validation
call.

Create Update Atom creates, revises, copies, or edits one Draft. Change Atom Status moves one selected revision through an admitted transition and applies its replacement and containment effects.

Atom File Reader searches and reads admitted Project carriers. Atom File Writer stages and applies guarded changes and recovers interrupted moves. These L1 Adapters import only their own Package and declared libraries. Both L2 Tools import the L1 Atom File Reader and Atom File Writer directly.

Use the Current catalog compatibility entry for Current calls. In selected
mode, use the declared C112 read entry with the exact Runtime and Project
binding and C111's own SELECT credential. The selected catalog reads cover
only the committed lifecycle catalog and exact Atom paths. It validates file changes
through the existing guard. A source receipt identifies verified carriers
and paths. Projection publication has a separate receipt.
