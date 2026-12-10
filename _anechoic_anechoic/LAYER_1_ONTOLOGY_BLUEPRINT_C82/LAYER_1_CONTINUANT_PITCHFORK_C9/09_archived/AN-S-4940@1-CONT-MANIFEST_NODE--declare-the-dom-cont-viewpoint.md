---
atom_family: SPEC
atom_id: AN-S-4940
concern:
  subject: Continuant Viewpoint
  path: Model/Graph/Viewpoint/Domain Viewpoint
  relation: is_contained_by
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "archived"
  version: 1
  updated_at: "2026-11-26T18:00:26.182530+00:00"
---
## Summary

Declare the DOM/CONT Viewpoint

## Semantics

Continuant Declarations define the Domain Model.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class ContinuantViewpoint(Viewpoint):
    node.viewpoint_path = value(fixed='DOM/CONT')
    node.control_flow = value(fixed='Declarative')
```
