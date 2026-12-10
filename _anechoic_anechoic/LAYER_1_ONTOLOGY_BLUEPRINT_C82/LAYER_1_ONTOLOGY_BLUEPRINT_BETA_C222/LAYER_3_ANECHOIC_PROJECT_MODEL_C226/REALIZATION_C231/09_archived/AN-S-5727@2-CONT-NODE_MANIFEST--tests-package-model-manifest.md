---
Atom Family: SPEC
Atom ID: AN-S-5727
Concern:
  Subject: Tests Package
  Path: Graph/Node//Artifact//SSOT//Realization/Structure/Package
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5727@1
State:
  Status: archived
  Version: 2
---

## Summary

Tests Package Model Manifest

## Meaning

The `__tests` folder suffix marks a Tests Package and its descendants.

## Formal Manifest

```lean
def tests_package : Node where
  ref := ⟨package.ref.name ++ "//Tests Package"⟩
  properties := []
  authority := "SSOT"

def tests_package_parent : ModelRelationFact :=
  ⟨tests_package.ref.name, is_narrower_than, package.ref.name⟩
```
