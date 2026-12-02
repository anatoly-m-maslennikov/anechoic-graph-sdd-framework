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
  updated_at: '2026-12-02T11:19:51.728399+00:00'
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
{'code': {'imports': ['C112',
                      'CS7',
                      'tool_http_contract.tool_http_contract__shared.tool_failure',
                      'runtime_contracts.model_runtime_client',
                      'runtime_contracts.runtime_contracts__shared.formal_spec_request'],
          'exports': {'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.invoke': {'private': ['C45',
                                                                                                                                              'C91']},
                      'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.descriptors': {'private': ['C45',
                                                                                                                                                   'C91']}}}}
```

## Component Contract

Provide one Tool dispatch entry for the Current and Beta Backend. It owns direct request admission and the C75 validation call.

Create Update Atom creates, revises, copies, or edits one Draft. It also edits the Content of an exact Current Ticket Asset. Change Atom Status moves one selected revision through an admitted transition and applies its replacement and containment effects.

Atom File Reader searches and reads admitted Project carriers. Atom File Writer stages and applies guarded changes and recovers interrupted moves. These L1 Adapters import only their own Package and declared libraries. Both L2 Tools import the L1 Atom File Reader and Atom File Writer directly.

Both Tools also import the Programmatic L0 Database Read-only Library directly. The Backend supplies the Project and Kernel binding. The Tools read governing facts from the Library and apply all durable effects to Project files. A write receipt identifies the verified carriers and paths.
