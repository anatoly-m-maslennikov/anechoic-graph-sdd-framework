---
Atom Family: SPEC
Atom ID: AN-S-5795
Concern:
  Subject: IS_NARROWER_THAN
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5795@1
  - AN-S-5795@2
State:
  Status: archived
  Version: 3
---

## Summary

IS_NARROWER_THAN

## Meaning

Relate a narrower Model kind to its broader kind.
The narrower kind inherits applicable Property and Relation constraints.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
import Anechoic.Atoms.AN_S_5794
def is_narrower_than : Relation where
  name := "IS_NARROWER_THAN"
  endpoints := [
    { source := { level := .model_entities }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  acyclic := true
  short_notations := [⟨.canonical, "<//", .source_then_target⟩]

def is_narrower_than_parent : ModelRelationFact :=
  relation_model_parent is_narrower_than
```
