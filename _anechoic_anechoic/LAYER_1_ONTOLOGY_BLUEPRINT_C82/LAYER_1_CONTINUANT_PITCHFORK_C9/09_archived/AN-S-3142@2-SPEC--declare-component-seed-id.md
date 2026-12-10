---
atom_family: SPEC
atom_id: AN-S-3142
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
state:
  status: "archived"
  version: 2
  updated_at: '2026-11-22T08:56:40.513203+00:00'
---

## Summary

Declare Component Seed ID

## Claim scope

MODEL//ANECHOIC <+ Node//Artifact//Atom//Spec Atom//Component Seed Manifest.Component Seed ID

## Claim

### Formal Claim

```python
from anechoic.formal_claims import declare_entity

declare_entity(
    entity_name='Component Seed ID',
    entity_kind='Property',
    relation_name='IS_PROPERTY_OF',
    base_path='Node//Artifact//Atom//Spec Atom//Component Seed Manifest',
    value_format=str,
    value_cardinality=1,
    property_occurrence_cardinality=1,
)
```
