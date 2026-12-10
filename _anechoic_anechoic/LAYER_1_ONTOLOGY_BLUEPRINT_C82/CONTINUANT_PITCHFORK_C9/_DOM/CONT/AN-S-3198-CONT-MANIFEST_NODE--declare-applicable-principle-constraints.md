---
atom_family: SPEC
atom_id: AN-S-3198
concern:
  subject: Constraints
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Applicable Principle
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "active"
  version: 6
  updated_at: "2026-11-28T11:00:50.522707+00:00"
---

## Summary

Declare Applicable Principle Constraints

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import ApplicablePrinciple, NodeConstraints, Project

class Constraints(NodeConstraints):
    bearer = ApplicablePrinciple
    node.constraints.instance_relations = {'IS_CONTAINED_BY': {'target_entity_paths': (Project,)}}
```
