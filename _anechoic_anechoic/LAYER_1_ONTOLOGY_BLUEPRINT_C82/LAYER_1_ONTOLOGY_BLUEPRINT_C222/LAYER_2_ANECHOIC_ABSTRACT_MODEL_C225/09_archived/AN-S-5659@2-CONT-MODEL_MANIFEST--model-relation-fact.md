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
  IS_REPLACEMENT_FOR:
  - AN-S-5659@1
State:
  Status: archived
  Version: 2
---

## Summary

Model Relation Fact

## Meaning

A Model Relation fact binds two qualified declarations through a Relation.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5694
structure ModelRelationFact where
  source : String
  relation : Relation
  target : String
```
