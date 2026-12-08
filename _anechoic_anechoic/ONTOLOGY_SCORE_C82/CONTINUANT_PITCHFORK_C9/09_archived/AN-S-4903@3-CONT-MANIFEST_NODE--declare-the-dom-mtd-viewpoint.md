---
atom_family: SPEC
atom_id: AN-S-4903
concern:
  subject: Methodology Viewpoint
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
  version: 3
  updated_at: "2026-11-26T18:00:26.188100+00:00"
---

## Summary

Declare the DOM/MTD Viewpoint

## Semantics

Defines actions, workflows, and the conditions that govern their execution in a Domain.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class MethodologyViewpoint(Viewpoint):
    node.viewpoint_path = value(fixed='DOM/MTD')
    node.control_flow = value(fixed='Imperative')
```
