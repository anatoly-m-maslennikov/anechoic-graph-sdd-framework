---
atom_family: SPEC
atom_id: AN-S-4832
concern:
  subject: Session Context
  path: Model/Graph/Node//Ephemeral
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: active
  version: 6
  updated_at: "2026-11-28T10:28:09.160093+00:00"
---

## Summary

Declare Session Context

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Ephemeral

class SessionContext(Ephemeral):
    pass
```
