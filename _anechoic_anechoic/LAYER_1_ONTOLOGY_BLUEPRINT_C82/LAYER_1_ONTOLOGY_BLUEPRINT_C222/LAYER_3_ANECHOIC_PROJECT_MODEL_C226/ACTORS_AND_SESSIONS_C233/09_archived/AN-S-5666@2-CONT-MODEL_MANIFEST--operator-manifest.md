---
Atom Family: SPEC
Atom ID: AN-S-5666
Concern:
  Subject: Operator
  Path: Actor
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5666@1
State:
  Status: archived
  Version: 2
---

## Summary

Operator Manifest

## Meaning

An Operator takes part in Project work as a human Actor.
Its direct broader type is Actor.

## Formal Manifest

```lean
def operator_parent : ModelRelationFact :=
  ⟨"Actor//Operator", is_narrower_than, actor_parent.source⟩
```
