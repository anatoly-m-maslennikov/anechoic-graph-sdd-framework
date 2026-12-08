---
atom_family: SPEC
atom_id: AN-S-4907
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T15:54:03.413283+00:00"

---

## Summary

Declare the SWD Viewpoint

## Semantics

Groups engineering rules for implementing and maintaining software.

## Claim scope

MODEL//ANECHOIC <+ Graph/Viewpoint/Software Development Viewpoint

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class SoftwareDevelopmentViewpoint(Viewpoint):
    node.viewpoint_path = value(fixed='SWD')
```
