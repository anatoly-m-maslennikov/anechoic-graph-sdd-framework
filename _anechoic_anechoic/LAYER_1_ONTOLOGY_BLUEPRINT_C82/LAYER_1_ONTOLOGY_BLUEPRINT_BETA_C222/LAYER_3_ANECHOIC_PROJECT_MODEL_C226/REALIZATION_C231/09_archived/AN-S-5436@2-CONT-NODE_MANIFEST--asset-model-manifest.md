---
Atom Family: SPEC
Atom ID: AN-S-5436
Concern:
  Subject: Asset
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5436@1
State:
  Status: archived
  Version: 2
---

## Summary

Asset Model Manifest

## Meaning

Asset is the default Module type for a non-executable file.

## Formal Manifest

```lean
def asset : Node where
  ref := ⟨module_node.ref.name ++ "//Asset"⟩
  properties := []
  authority := "SSOT"

def asset_parent : ModelRelationFact :=
  ⟨asset.ref.name, is_narrower_than, module_node.ref.name⟩
```
