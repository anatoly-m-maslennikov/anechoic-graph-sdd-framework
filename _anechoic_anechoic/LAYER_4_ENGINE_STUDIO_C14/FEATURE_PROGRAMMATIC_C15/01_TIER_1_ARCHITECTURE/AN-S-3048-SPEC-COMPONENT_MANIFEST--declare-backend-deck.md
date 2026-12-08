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
  status: "active"
  version: 7
  updated_at: "2026-12-01T00:36:28.556910+00:00"
---
## Summary

Declare Backend Deck

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C60',
    layer=2,
    name='Backend Deck',
    viewpoint_whitelist=['SPEC'],
)
```