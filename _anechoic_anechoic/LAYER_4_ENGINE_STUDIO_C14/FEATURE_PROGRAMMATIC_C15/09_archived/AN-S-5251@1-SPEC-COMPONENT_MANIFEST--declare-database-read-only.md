---
atom_family: SPEC
atom_id: AN-S-5251
container:
  component: C15
tier: 1
context:
  template: component_manifest
  lens: SPEC
state:
  status: archived
  version: 1
  updated_at: '2026-12-01T00:14:00+00:00'
---
## Summary

Declare Database Read-only

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C112',
    name='Database Read-only',
    layer=0,
    lens_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'imports': [],
          'exports': {'database_reader__pub.open_project_database': {'private': ['C111',
                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS',
                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM']},
                      'kernel_read__pub.KernelReadError': {'private': ['C111']},
                      'database_reader__pub.DatabaseReader': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
                      'database_reader__pub': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']}}},
 'io': {'client': {'lifecycle_catalog': {'component': 'C59', 'interface': 'database_api'}}}}
```

## Component Contract

Provide an in-process Library imported by both Atom Lifecycle Tools. Send read-only
SQL requests to the existing Kernel process. For one admitted Project,
return one governing catalog generation for validation and placement.
Provide exact Atom lookup when published coverage can establish a
unique revision. The caller decides when to fall back to the filesystem.

Import no Programmatic Package. Expose no database write operation.
