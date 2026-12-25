---
Atom Family: SPEC
Atom ID: AN-S-5693
Concern:
  Subject: Recorded
  Path: Graph/Node//Artifact//SSOT
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5693@1
State:
  Status: archived
  Version: 2
---

## Summary

Recorded Model Manifest

## Meaning

A Recorded Artifact represents an observed occurrence.

## Formal Manifest

```lean
def recorded : Node where
  ref := ⟨ssot_artifact.ref.name ++ "//Recorded"⟩
  properties := []
  authority := "SSOT"

def recorded_parent : ModelRelationFact :=
  ⟨recorded.ref.name, is_narrower_than, ssot_artifact.ref.name⟩
```
