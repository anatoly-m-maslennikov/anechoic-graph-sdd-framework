---
atom_family: SPEC
atom_id: AN-S-5253
container:
  component: C110
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: active
  version: 3
  updated_at: '2026-12-02T06:14:55.684294+00:00'
---
## Summary

Declare Component Lifecycle Tools

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C114',
    name='Component Lifecycle Tools',
    layer=0,
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'imports': [],
          'exports': {'component_rename__pub.rename_component_directory': {'private': ['C66']}}},

 'process': {'host': 'C43'},
 'io': {'server': {'component_directory_rename': {'transport': 'in_process',
                                                  'entry': 'component_rename__pub.rename_component_directory'}}},
 'state': {'mode': 'local', 'channels': {'PROJECT_MOUNT': 'rw'}}}
```

## Component Contract

Authorize one Component directory rename requested by the Project
Orchestrator. Bind the capability to the selected Project, its governing
Manifest, the Component, the committed input basis, and the exact source
and destination. Verify each path inside the Project control root.

Use the explicit destination for the Component in the admitted Project
Manifest under `parameters.project.component_destinations`. The path is
relative to the control root.
Return a receipt with the Component, paths, directory witness, and input
basis. On retry, verify the destination witness before returning a
refreshed receipt. The operation must not overwrite an occupied path.

The Orchestrator waits for committed Atom and affected Realization
coverage before it advances the applied Structure hash. This Component
provides only the directory rename operation.
