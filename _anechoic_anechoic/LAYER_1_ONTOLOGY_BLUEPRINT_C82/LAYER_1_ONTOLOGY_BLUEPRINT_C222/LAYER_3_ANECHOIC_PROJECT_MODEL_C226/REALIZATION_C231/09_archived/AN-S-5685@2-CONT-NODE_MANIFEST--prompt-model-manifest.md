---
Atom Family: SPEC
Atom ID: AN-S-5685
Concern:
  Subject: Prompt
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts
  Relation: IS_CONTAINED_BY
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5685@1
State:
  Status: archived
  Version: 2
---

## Summary

Prompt Model Manifest

## Meaning

A Prompt provides instructions consumed by an agent.

## Formal Manifest

```lean
def prompt : Node where
  ref := ⟨content_artifacts.ref.name ++ "/Prompt"⟩
  properties := []
  authority := "SSOT"

def prompt_parent : ModelRelationFact :=
  ⟨prompt.ref.name, is_contained_by, content_artifacts.ref.name⟩
```
