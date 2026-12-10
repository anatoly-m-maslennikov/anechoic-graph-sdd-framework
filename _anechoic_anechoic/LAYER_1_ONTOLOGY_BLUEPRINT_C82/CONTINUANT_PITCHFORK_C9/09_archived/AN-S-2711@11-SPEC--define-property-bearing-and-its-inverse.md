---
atom_family: SPEC
atom_id: AN-S-2711
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
state:
  status: "archived"
  version: 11
  updated_at: '2026-11-21T12:50:38+00:00'
---

## Summary

Define Property bearing and its inverse

## Claim scope

MODEL//ANECHOIC <+ Relation//IS_PROPERTY_OF

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_relation

declare_relation(
    relation_name="IS_PROPERTY_OF",
    source_endpoint={"level": "model_entities"},
    target_endpoint={"level": "model_entities"},
    inverse_alias="HAS_PROPERTY",
    classifications={"Transitive": "no", "Functional": "yes"},
    inverse_classifications={"Transitive": "no", "Functional": "no"},
)
```

## Classification rationale

The link targets the immediate bearer. AN-S-2692 requires exactly one bearer for each Property occurrence.
