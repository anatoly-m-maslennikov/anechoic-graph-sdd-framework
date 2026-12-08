---
atom_family: SPEC
atom_id: AN-S-4898
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_property
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T15:54:03.206076+00:00"

---

## Summary

Declare Viewpoint Control Flow

## Semantics

A Viewpoint can preset Control Flow for the Spec Atoms that use it.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Viewpoint, Property

class ViewpointControlFlow(Property):
    name = 'Control Flow'
    bearer = Viewpoint
    property.value.format = str
    property.value.allowed = ('Declarative', 'Imperative')
```
