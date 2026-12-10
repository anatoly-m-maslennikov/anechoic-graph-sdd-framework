---
atom_family: SPEC
atom_id: AN-S-3151
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 3
  updated_at: "2026-11-26T15:54:02.406958+00:00"
---

## Summary

Declare Purpose Constraints

## Claim scope

MODEL//ANECHOIC <+ Graph/Node//Artifact//SSOT//Prescribed/Content/Atom//Specification//Purpose.Constraints

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import NodeConstraints, Purpose

def check_purpose(purpose: Purpose) -> bool:
    return bool(purpose.purpose.strip())

class Constraints(NodeConstraints):
    bearer = Purpose
    node.constraints.instance_check = check_purpose
```
