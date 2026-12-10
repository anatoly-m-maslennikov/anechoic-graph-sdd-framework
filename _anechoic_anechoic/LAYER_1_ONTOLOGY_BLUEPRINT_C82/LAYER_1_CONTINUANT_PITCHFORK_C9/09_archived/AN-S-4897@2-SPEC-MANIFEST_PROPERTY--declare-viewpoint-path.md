---
atom_family: SPEC
atom_id: AN-S-4897
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_property
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T15:54:03.195978+00:00"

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
