---
Atom Family: SPEC
Atom ID: AN-S-5510
Context:
  Template: model_manifest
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

Constraint Manifests

## Meaning

Model Constraints check declarations. Instance Constraints check one occurrence.
Population Constraints check a set of occurrences.

## Formal Manifest

```lean
inductive ConstraintScope where
  | model | instance | population
```
