---
atom_family: SPEC
atom_id: AN-S-3301
concern:
  subject: Encapsulation
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content/Atom//Specification//Purpose//Project Goal
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_property
  viewpoint: DOM/CONT
state:
  status: archived
  version: 4
  updated_at: "2026-11-26T15:52:34.413669+00:00"
---

## Summary

Set the Project Goal encapsulation

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Atom, ProjectGoal, Property

class Property3301(Property):
    name = 'Encapsulation'
    bearer = Atom
    property.value.allowed = ('white_box', 'black_box')
    property.applies_to = (ProjectGoal,)
    field_options = {'class_var': True, 'default': 'black_box'}
    property.value.format = str
```
