---
Atom Family: SPEC
Atom ID: AN-S-5682
Concern:
  Subject: Project Realization
  Path: Graph/Node//Artifact//SSOT//Realization/Structure/Package
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C226
State:
  Status: archived
  Version: 1
---

## Summary

Project Realization Model Manifest

## Meaning

A Project Realization groups the implementation of a Project.

## Formal Manifest

```lean
def project_realization : Node where
  ref := ⟨package.ref.name ++ "//Project Realization"⟩
  properties := []
  authority := "SSOT"

def project_realization_parent : ModelRelationFact :=
  ⟨project_realization.ref.name, is_narrower_than, package.ref.name⟩
```
