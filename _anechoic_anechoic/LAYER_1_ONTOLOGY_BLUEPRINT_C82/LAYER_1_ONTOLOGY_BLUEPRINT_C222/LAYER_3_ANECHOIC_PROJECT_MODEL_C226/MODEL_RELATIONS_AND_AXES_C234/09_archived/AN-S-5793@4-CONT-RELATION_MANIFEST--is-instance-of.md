---
Atom Family: SPEC
Atom ID: AN-S-5793
Concern:
  Subject: IS_INSTANCE_OF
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
  - AN-S-5793@1
  - AN-S-5793@2
  - AN-S-5793@3
State:
  Status: archived
  Version: 4
---

## Summary

IS_INSTANCE_OF

## Meaning

Relate an instance to the Model entity that classifies it.
This applies to instances classified by the Model.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5794
import Anechoic.Atoms.AN_S_5823
def is_instance_of : Relation where
  name := "IS_INSTANCE_OF"
  endpoints := [
    { source := { level := .instances }
      target := { level := .model_entities } }
  ]
  definition := .ssot
  short_notations := [⟨.canonical, "<$", .source_then_target⟩]

def is_instance_of_parent : ModelRelationFact :=
  relation_model_parent is_instance_of
```
