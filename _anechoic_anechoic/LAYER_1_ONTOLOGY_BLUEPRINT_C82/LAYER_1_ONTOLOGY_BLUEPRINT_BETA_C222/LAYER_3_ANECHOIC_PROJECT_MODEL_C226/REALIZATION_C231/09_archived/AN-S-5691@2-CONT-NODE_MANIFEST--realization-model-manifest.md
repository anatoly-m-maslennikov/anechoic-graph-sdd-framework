---
Atom Family: SPEC
Atom ID: AN-S-5691
Concern:
  Subject: Realization
  Path: Graph/Node//Artifact//SSOT
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5691@1
State:
  Status: archived
  Version: 2
---

## Summary

Realization Model Manifest

## Meaning

A Realization describes the implemented system.

## Formal Manifest

```lean
def realization : Node where
  ref := ⟨ssot_artifact.ref.name ++ "//Realization"⟩
  properties := []
  authority := "SSOT"

def realization_parent : ModelRelationFact :=
  ⟨realization.ref.name, is_narrower_than, ssot_artifact.ref.name⟩
```
