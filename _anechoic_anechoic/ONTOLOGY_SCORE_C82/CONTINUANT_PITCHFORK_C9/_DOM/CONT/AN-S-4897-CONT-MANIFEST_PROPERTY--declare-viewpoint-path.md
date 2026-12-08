---
atom_family: SPEC
atom_id: AN-S-4897
concern:
  subject: Viewpoint Path
  path: Model/Graph/Viewpoint
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_property
  viewpoint: DOM/CONT
state:
  status: "active"
  version: 3
  updated_at: "2026-11-26T15:52:36.483867+00:00"
---

## Summary

Declare Viewpoint Path

## Semantics

The full Viewpoint path identifies one Viewpoint in the Project.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Viewpoint, Property

class ViewpointPath(Property):
    name = 'Viewpoint Path'
    bearer = Viewpoint
    property.value.format = str
```
