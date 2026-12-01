---
atom_family: SPEC
atom_id: AN-S-3071
container:
  component: C16
tier: 1
context:
  template: component_manifest
  lens: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3071@7
state:
  status: "active"
  version: 8
  updated_at: '2026-12-01T10:21:02.918130+00:00'
---
## Summary

Declare SINGLE_ACTIONS

## Purpose

Group Atom admission and validation with the Projection Actions. The Projection Actions deliver the Entity Tree, Contract Graph, and Subject Projections.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C31',
    layer=2,
    name='SINGLE_ACTIONS',
    lens_whitelist=['DES', 'SPEC', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-closed'}, 'state': 'local'}
```