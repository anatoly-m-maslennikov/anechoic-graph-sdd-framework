---
atom_family: SPEC
atom_id: AN-S-3048
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 6
  updated_at: '2026-11-29T13:58:44+00:00'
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
