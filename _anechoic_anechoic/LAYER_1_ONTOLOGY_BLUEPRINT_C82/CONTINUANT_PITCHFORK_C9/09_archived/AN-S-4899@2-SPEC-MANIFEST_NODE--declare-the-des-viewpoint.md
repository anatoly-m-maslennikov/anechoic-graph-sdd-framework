---
atom_family: SPEC
atom_id: AN-S-4899
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T15:54:03.242978+00:00"

---

## Summary

Declare the DES Viewpoint

## Semantics

Groups architecture descriptions, design decisions, interfaces, and their rationale.

## Claim scope

MODEL//ANECHOIC <+ Graph/Viewpoint/Design Viewpoint

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class DesignViewpoint(Viewpoint):
    node.viewpoint_path = value(fixed='DES')
```
