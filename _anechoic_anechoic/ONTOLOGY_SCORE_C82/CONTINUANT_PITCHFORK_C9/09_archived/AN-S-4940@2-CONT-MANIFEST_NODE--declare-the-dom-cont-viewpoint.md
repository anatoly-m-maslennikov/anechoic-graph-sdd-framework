---
atom_family: SPEC
atom_id: AN-S-4940
concern:
  subject: CONTINUANT
  path: Model/Graph/Viewpoint//SPEC//DES//DOM
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T18:06:59.591111+00:00"
---
## Summary

Declare the DOM/CONT Viewpoint

## Semantics

Continuant Declarations define the Domain Model.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import DomainViewpoint

class ContinuantViewpoint(DomainViewpoint):
    node.viewpoint_path = value(fixed='DOM/CONT')
    node.control_flow = value(fixed='Declarative')
```
