---
Atom Family: SPEC
Atom ID: AN-S-5489
Concern:
  Subject: Carrier
  Path: Model
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5489@1
State:
  Status: archived
  Version: 2
---

## Summary

Carrier Manifest

## Meaning

A Carrier holds or represents an entity.
The representation and the entity each have their own identity.

## Formal Manifest

```lean
def carrier_parent : ModelRelationFact :=
  ⟨"Carrier", is_contained_by, anechoic_model.address⟩
```
