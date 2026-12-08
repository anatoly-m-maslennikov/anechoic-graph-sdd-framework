---
atom_family: SPEC
atom_id: AN-S-3048
container:
  component: C14
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 5
  updated_at: '2026-11-29T02:30:53+00:00'
---

## Summary

Declare Backend Deck

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C60',
    name='Backend Deck',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-open'}}
```
