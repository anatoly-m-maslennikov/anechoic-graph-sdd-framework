---
Atom Family: SPEC
Atom ID: AN-S-5659
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
State:
  Status: archived
  Version: 1
---

## Summary

Model Relation Fact

## Meaning

A Model Relation fact binds two qualified declarations through a Relation.

## Formal Manifest

```lean
structure ModelRelationFact where
  source : String
  relation : Relation
  target : String
```
