---
Atom Family: SPEC
Atom ID: AN-S-5510
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5510@2
  - AN-S-5510@1
State:
  Status: active
  Version: 3
---

## Summary

Constraint Manifests

## Meaning

Model Constraints check declarations. Instance Constraints check one occurrence.
Population Constraints check a set of occurrences.

## Formal Manifest

```lean
namespace Anechoic.Model

inductive ConstraintScope where
  | model | instance | population

end Anechoic.Model
```
