---
atom_family: SPEC
atom_id: AN-S-3146
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 4
  updated_at: '2026-11-24T22:59:07.714540+00:00'
---

## Summary

Declare Project Constraints

## Claim scope

MODEL//ANECHOIC <+ Graph/Node//Artifact//SSOT//Prescribed/Structure/Component//Project Spec.Constraints

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import NodeConstraints, Project

class Constraints(NodeConstraints):
    bearer = Project
    instance_relation_constraints = {'CHILD_OF': {'targets_per_source': 0}, 'CONTAINED_BY': {'targets_per_source': 0}}
```
