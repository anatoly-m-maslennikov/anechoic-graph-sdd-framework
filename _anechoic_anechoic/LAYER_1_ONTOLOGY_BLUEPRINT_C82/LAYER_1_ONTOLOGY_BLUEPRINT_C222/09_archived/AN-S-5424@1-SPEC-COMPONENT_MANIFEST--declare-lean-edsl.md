---
atom_family: SPEC
atom_id: AN-S-5424
container:
  component: C222
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 1
  updated_at: '2026-12-10T17:13:15.069668+00:00'
---
## Summary

Declare Lean eDSL

## Purpose

Define the shared Lean declaration primitives and validation machinery.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C224',
    name='Lean eDSL',
    layer=1,
    viewpoint_whitelist=['SPEC'],
)
```
