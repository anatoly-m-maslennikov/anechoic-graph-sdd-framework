---
Atom Family: SPEC
Atom ID: AN-S-5427
Concern:
  Subject: Actor
  Path: Model
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5427@1
State:
  Status: archived
  Version: 2
---

## Summary

Actor Manifest

## Meaning

An Actor participates in Project work.
It describes who takes part.

## Formal Manifest

```lean
def actor_parent : ModelRelationFact :=
  ⟨"Actor", is_contained_by, anechoic_model.address⟩
```
