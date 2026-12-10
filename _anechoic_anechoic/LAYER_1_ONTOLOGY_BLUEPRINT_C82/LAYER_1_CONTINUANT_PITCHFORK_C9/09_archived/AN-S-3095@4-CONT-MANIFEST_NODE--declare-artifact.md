---
atom_family: SPEC
atom_id: AN-S-3095
concern:
  subject: Artifact
  path: Model/Graph/Node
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
  updated_at: "2026-11-26T17:13:49.010412+00:00"
---

## Summary

Declare Artifact

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Node

class Artifact(Node):
    pass
```
