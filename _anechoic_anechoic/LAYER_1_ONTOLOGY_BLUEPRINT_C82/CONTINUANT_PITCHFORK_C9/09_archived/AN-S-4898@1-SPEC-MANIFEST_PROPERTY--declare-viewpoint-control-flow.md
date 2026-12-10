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
  version: 1
  updated_at: "2026-11-25T12:40:53.188438+00:00"
relations:
  IS_REFERENCE:
  - AN-T-3922@1
---

## Summary

Declare Viewpoint Control Flow

## Semantics

A Viewpoint can preset Control Flow for the Spec Atoms that use it.

## Claim scope

MODEL//ANECHOIC <+ Graph/Viewpoint.Control Flow

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Viewpoint, Property

class ViewpointControlFlow(Property):
    name = 'Control Flow'
    bearer = Viewpoint
    value_format = str
    allowed_values = ('Declarative', 'Imperative')
```
