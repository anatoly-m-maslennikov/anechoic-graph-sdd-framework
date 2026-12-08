---
atom_family: SPEC
atom_id: AN-S-3096
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 3
  updated_at: "2026-11-26T15:54:02.041932+00:00"
---

## Summary

Declare Ephemeral

## Claim scope

MODEL//ANECHOIC <+ Graph/Node//Ephemeral

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Node

class Ephemeral(Node):
    pass
```
