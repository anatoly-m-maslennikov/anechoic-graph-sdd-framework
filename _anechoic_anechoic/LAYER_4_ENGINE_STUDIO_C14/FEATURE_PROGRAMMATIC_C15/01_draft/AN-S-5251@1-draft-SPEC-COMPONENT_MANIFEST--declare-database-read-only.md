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
  status: draft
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
          'exports': {'FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.database_reader__pub.DatabaseReader': {'private': ['C91']},
                      'FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub.KernelRead': {'private': ['C91']},
                      'FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.kernel_read__pub.KernelReadError': {'private': ['C91']},
                      'FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.lifecycle_catalog__pub.read_catalog': {'private': ['C91']},
                      'FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.lifecycle_catalog__pub.component_directory': {'private': ['C91']},
                      'FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.lifecycle_catalog__pub.find_atom_path': {'private': ['C91']}}},
 'io': {'client': {'lifecycle_catalog': {'component': 'C59', 'interface': 'sql_read'}}}}
```

## Component Contract

Send read-only SQL requests to the Kernel. For one admitted Project, return a single governing catalog generation for validation and placement. Provide exact Atom lookup when published coverage can establish a unique revision. The caller decides when to fall back to the filesystem.

Import no Programmatic Package. Expose no database write operation.
