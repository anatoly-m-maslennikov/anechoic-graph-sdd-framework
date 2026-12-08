---
atom_family: SPEC
atom_id: AN-S-5005
concern:
  subject: Tier
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Solution.Header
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
  updated_at: "2026-11-28T11:00:50.522707+00:00"
---

## Summary

Declare Solution Tier

## Formal Manifest

```python anechoic-edsl
from anechoic.model import Property, Solution, SpecAtom

class Property5005(Property):
    name = 'Tier'
    bearer = SpecAtom.Header
    property.value.allowed = (0,)
    property.applies_to = (Solution,)
```
