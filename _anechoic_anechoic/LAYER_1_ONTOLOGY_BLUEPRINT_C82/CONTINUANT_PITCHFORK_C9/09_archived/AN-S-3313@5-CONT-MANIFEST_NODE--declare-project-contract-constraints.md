---
atom_family: SPEC
atom_id: AN-S-3313
concern:
  subject: Constraints
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content/Atom//Specification//Contract//Project Contract
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: archived
  version: 5
  updated_at: "2026-11-26T15:52:34.499219+00:00"
---

## Summary

Declare Project Contract Constraints

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import NodeConstraints, Project, ProjectContract

class Constraints(NodeConstraints):
    bearer = ProjectContract
    node.constraints.instance_relations = {'IS_CONTAINED_BY': {'target_entity_paths': (Project,), 'targets_per_source': 1}}
```
