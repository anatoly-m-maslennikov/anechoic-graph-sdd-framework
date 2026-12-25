---
Atom Family: SPEC
Atom ID: AN-S-5720
Concern:
  Subject: SSOT
  Path: Graph/Node//Artifact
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

SSOT Model Manifest

## Meaning

An SSOT Artifact provides the source of truth for what it represents.

## Formal Manifest

```lean
def ssot_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//SSOT"⟩
  properties := []
  authority := "SSOT"

def ssot_artifact_parent : ModelRelationFact :=
  ⟨ssot_artifact.ref.name, is_narrower_than, artifact.ref.name⟩
```
