---
atom_family: SPEC
atom_id: AN-S-2674
container:
  component: C9
tier: 1
context:
  viewpoint: DES
state:
  status: "archived"
  version: 23
  updated_at: "2026-11-25T20:12:32.572091+00:00"
---
## Summary

Derive Recursive Containment from Direct Containment

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_relation

declare_relation(
    relation_name="CONTAINS_RECURSIVELY",
    derived_from="CONTAINS",
    source_endpoint={"level": "model_entities_or_instances"},
    target_endpoint={"level": "model_entities_or_instances"},
)
```

## Semantics

The Host recursively contains the Target when one or more successive `CONTAINS` links lead from Host to Target. Intermediate Entities need only satisfy the endpoint constraints of `CONTAINS`. Derive this Relation from the existing links.

## Classifications

| Relation | Transitive | Functional |
| --- | --- | --- |
| `CONTAINS_RECURSIVELY` | yes | no |

A `CONTAINS` path can be extended by another `CONTAINS` path. A Host can recursively contain several targets.
