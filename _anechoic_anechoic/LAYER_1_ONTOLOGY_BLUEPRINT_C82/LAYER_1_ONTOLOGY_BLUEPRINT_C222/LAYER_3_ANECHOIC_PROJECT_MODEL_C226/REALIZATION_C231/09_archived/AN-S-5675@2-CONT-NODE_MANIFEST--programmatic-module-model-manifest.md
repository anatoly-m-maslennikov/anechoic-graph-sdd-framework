---
Atom Family: SPEC
Atom ID: AN-S-5675
Concern:
  Subject: Programmatic Module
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
  - AN-S-5675@1
State:
  Status: archived
  Version: 2
---

## Summary

Programmatic Module Model Manifest

## Meaning

A Programmatic Module carries executable code in an ordinary Package.

## Formal Manifest

```lean
def programmatic_module : Node where
  ref := ⟨module_node.ref.name ++ "//Programmatic Module"⟩
  properties := []
  authority := "SSOT"

def programmatic_module_parent : ModelRelationFact :=
  ⟨programmatic_module.ref.name, is_narrower_than, module_node.ref.name⟩
```
