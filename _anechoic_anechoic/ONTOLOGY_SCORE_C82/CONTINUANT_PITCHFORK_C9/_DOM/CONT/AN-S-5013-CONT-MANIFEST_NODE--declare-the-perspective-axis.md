---
atom_family: SPEC
atom_id: AN-S-5013
concern:
  subject: Perspective
  path: Model/Graph/Node
  relation: has_axis
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: active
  version: 3
  updated_at: '2026-11-28T19:42:40.433917+00:00'
---

## Summary

Declare the Perspective Axis

## Semantics

To Be states what should hold. As Is describes the realization. Recorded preserves an observation or event.

## Formal Manifest

```python anechoic-edsl
from anechoic.model import Node

axis(
    name=Perspective,
    bearer=Node,
    allowed_values=("To Be", "As Is", "Recorded"),
)
```
