---
atom_family: SPEC
atom_id: AN-S-3113
concern:
  subject: Contract
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content/Atom//Specification
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "archived"
  version: 4
  updated_at: "2026-11-26T17:13:49.065602+00:00"
---

## Summary

Declare Contract

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import SpecAtom

class Contract(SpecAtom):
    pass
```
