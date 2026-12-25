---
Atom Family: SPEC
Atom ID: AN-S-5668
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5668@1
State:
  Status: archived
  Version: 2
---

## Summary

Pattern Manifest Template

## Meaning

A Pattern names a set of reusable rules.
The rule type defines what the Pattern applies to.

## Formal Manifest

```lean
structure PatternManifest (Rule : Type) where
  name : String
  rules : List Rule
```
