---
atom_family: SPEC
atom_id: AN-S-3072
container:
  component: C16
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: active
  version: 7
  updated_at: '2026-11-30T20:16:29.407860+00:00'
---
## Summary

Declare WORKFLOWS

## Purpose

Reserve the Workflows group under C16. AN-S-2481@26 assigns logical
Tool policy to C18. AN-S-2422@12 assigns sequencing of independent
Atom Actions to C18.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C33',
    layer=2,
    name='WORKFLOWS',
    viewpoint_whitelist=[],
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-closed', 'imports': [], 'exports': {}},
 'io': {'server': {}},
 'state': {'reads': [], 'writes': []}}
```

## Component Contract

### Reserve the Workflows group

#### Guarantee

C33 has zero process entry points and owns zero runtime state.
Use the declared native Atom Lifecycle interface in AN-S-3056@73
for its existing operations. The Single Actions Runtime executes
those operations through the C31 lifecycle worker.