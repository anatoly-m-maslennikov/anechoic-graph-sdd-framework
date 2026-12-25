---
atom_family: SPEC
atom_id: AN-S-5425
container:
  component: C222
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 1
  updated_at: '2026-12-10T17:13:15.082515+00:00'
---
## Summary

Declare Anechoic Abstract Model

## Purpose

Define the abstract Node, Property, Relation, and Axis kinds.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C225',
    name='Anechoic Abstract Model',
    layer=2,
    viewpoint_whitelist=['SPEC'],
)
```
