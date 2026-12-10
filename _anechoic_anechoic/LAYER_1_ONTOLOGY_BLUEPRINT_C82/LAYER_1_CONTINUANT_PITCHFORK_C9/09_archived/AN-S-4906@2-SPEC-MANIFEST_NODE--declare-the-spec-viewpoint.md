---
atom_family: SPEC
atom_id: AN-S-4906
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T15:54:03.398239+00:00"

---

## Summary

Declare the SPEC Viewpoint

## Semantics

Groups definitions and constraints that specify the Model and its instances.

## Claim scope

MODEL//ANECHOIC <+ Graph/Viewpoint/Specification Viewpoint

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class SpecificationViewpoint(Viewpoint):
    node.viewpoint_path = value(fixed='SPEC')
```
