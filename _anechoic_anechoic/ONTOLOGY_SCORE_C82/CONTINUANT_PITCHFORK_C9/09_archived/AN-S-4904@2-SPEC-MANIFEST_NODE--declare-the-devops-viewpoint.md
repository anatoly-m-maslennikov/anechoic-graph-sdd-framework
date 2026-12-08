---
atom_family: SPEC
atom_id: AN-S-4904
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T15:54:03.373448+00:00"

---

## Summary

Declare the DevOps Viewpoint

## Semantics

Groups how the Project builds, delivers, deploys, and operates its realization.

## Claim scope

MODEL//ANECHOIC <+ Graph/Viewpoint/DevOps Viewpoint

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class DevOpsViewpoint(Viewpoint):
    node.viewpoint_path = value(fixed='DevOps')
```
