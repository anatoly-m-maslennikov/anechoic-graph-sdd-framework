---
Atom Family: SPEC
Atom ID: AN-S-5667
Concern:
  Subject: Package
  Path: Graph/Node//Artifact//SSOT//Realization/Structure
  Relation: IS_CONTAINED_BY
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5667@1
State:
  Status: archived
  Version: 2
---

## Summary

Package Model Manifest

## Meaning

A Package groups implementation or asset files in a folder.

## Formal Manifest

```lean
def package : Node where
  ref := ⟨realization_structure.ref.name ++ "/Package"⟩
  properties := []
  authority := "SSOT"

def package_parent : ModelRelationFact :=
  ⟨package.ref.name, is_contained_by, realization_structure.ref.name⟩
```
