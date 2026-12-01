---
atom_family: SPEC
atom_id: AN-S-5251
container:
  component: C15
tier: 1
context:
  template: component_manifest
  lens: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5251@4
state:
  status: active
  version: 5
  updated_at: '2026-12-01T17:12:37+00:00'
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

Provide an in-process read-only Library imported by both Tools. Send
Project-scoped SQL reads to the Kernel for the Project identified by
the Backend-supplied prefix. Return the pinned Model
generation, compiled schemas, Allowed Transitions, Transition Workflows,
and admitted Component and placement facts. Read these facts in both Atom search modes.

In database search mode, resolve the selector against staging data for
the same Project and pinned Model generation. Return the exact Revision
binding, actual filename and path, and carrier digest. Return evidence
that the staging snapshot covers all candidates for the lookup and
matches the Project source state. A missing or stale snapshot cannot
prove a match is unique. The Tool uses this evidence to refuse a
missing, stale, or ambiguous selection and verifies the carrier on
disk before writing.

Import only this Anechoic Package. Expose no database write or validation
operation. The Tool owns any schema cache.
