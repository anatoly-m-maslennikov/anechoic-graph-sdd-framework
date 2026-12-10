---
Atom Family: SPEC
Atom ID: AN-S-5511
Concern:
  Subject: Content Artifacts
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
  - AN-S-5511@1
State:
  Status: archived
  Version: 2
---

## Summary

Content Artifacts Model Manifest

## Meaning

Realization Content Artifacts group Modules, Assets, and Prompts.

## Formal Manifest

```lean
def content_artifacts : Node where
  ref := ⟨realization.ref.name ++ "/Content Artifacts"⟩
  properties := []
  authority := "SSOT"

def content_artifacts_parent : ModelRelationFact :=
  ⟨content_artifacts.ref.name, is_contained_by, realization.ref.name⟩
```
