---
Atom Family: SPEC
Atom ID: AN-S-5433
Concern:
  Subject: Artifact
  Path: Graph/Node
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5433@1
State:
  Status: archived
  Version: 2
---

## Summary

Artifact Model Manifest

## Meaning

An Artifact carries content or structure.

## Formal Manifest

```lean
def artifact : Node where
  ref := ⟨node_parent.source ++ "//Artifact"⟩
  properties := []
  authority := "SSOT"

def artifact_parent : ModelRelationFact :=
  ⟨artifact.ref.name, is_narrower_than, node_parent.source⟩
```
