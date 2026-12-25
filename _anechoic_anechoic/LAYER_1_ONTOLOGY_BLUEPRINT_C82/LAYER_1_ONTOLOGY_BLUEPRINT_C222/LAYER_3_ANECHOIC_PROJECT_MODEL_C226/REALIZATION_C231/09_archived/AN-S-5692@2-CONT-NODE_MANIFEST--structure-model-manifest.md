---
Atom Family: SPEC
Atom ID: AN-S-5692
Concern:
  Subject: Structure
  Path: Graph/Node//Artifact//SSOT//Realization
  Relation: IS_CONTAINED_BY
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5692@1
State:
  Status: archived
  Version: 2
---

## Summary

Structure Model Manifest

## Meaning

Realization Structure groups Packages.

## Formal Manifest

```lean
def realization_structure : Node where
  ref := ⟨realization.ref.name ++ "/Structure"⟩
  properties := []
  authority := "SSOT"

def realization_structure_parent : ModelRelationFact :=
  ⟨realization_structure.ref.name, is_contained_by, realization.ref.name⟩
```
