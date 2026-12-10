---
Atom Family: SPEC
Atom ID: AN-S-5503
Concern:
  Subject: Component Package
  Path: Graph/Node//Artifact//SSOT//Realization/Structure/Package//Programmatic Package
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5503@1
State:
  Status: archived
  Version: 2
---

## Summary

Component Package Model Manifest

## Meaning

A Component Package groups implementation code owned by a Component.

## Formal Manifest

```lean
def component_package : Node where
  ref := ⟨programmatic_package.ref.name ++ "//Component Package"⟩
  properties := []
  authority := "SSOT"

def component_package_parent : ModelRelationFact :=
  ⟨component_package.ref.name, is_narrower_than, programmatic_package.ref.name⟩
```
