---
atom_family: SPEC
atom_id: AN-S-4855
concern:
  subject: Temporal Kind
  path: Model/Graph/Classification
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
  updated_at: "2026-11-26T17:13:49.274114+00:00"
---

## Summary

Declare Temporal Kind

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Classification

class TemporalKind(Classification):
    pass
```
