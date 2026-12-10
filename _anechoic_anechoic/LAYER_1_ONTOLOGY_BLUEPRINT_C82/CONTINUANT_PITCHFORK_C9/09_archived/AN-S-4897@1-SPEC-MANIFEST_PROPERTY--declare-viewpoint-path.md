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
  version: 1
  updated_at: "2026-11-25T12:40:53.147959+00:00"
relations:
  IS_REFERENCE:
  - AN-T-3922@1
---

## Summary

Declare Viewpoint Path

## Semantics

The full Viewpoint path identifies one Viewpoint in the Project.

## Claim scope

MODEL//ANECHOIC <+ Graph/Viewpoint.Viewpoint Path

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Viewpoint, Property

class ViewpointPath(Property):
    name = 'Viewpoint Path'
    bearer = Viewpoint
    value_format = str
```
