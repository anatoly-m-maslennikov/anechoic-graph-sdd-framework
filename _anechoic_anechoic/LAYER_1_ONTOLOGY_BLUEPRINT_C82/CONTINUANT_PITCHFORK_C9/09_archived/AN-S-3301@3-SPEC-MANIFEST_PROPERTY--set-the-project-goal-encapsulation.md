---
atom_family: SPEC
atom_id: AN-S-3301
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_property
state:
  status: "archived"
  version: 3
  updated_at: "2026-11-26T15:54:02.658775+00:00"
---

## Summary

Set the Project Goal encapsulation

## Claim scope

MODEL//ANECHOIC <+ Graph/Node//Artifact//SSOT//Prescribed/Content/Atom//Specification//Purpose//Project Goal.Encapsulation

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
