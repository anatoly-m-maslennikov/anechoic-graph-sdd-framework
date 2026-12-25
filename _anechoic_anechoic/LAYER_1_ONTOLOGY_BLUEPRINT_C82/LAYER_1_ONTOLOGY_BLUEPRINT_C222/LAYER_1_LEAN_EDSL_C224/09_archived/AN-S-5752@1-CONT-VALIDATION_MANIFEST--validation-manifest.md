---
Atom Family: SPEC
Atom ID: AN-S-5752
Context:
  Template: validation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C224
State:
  Status: archived
  Version: 1
---

## Summary

Validation Manifest

## Formal Manifest

```lean
inductive ValidationScope where
  | model | real

abbrev ValidationScope.Result : ValidationScope → Type
  | .model => Option String
  | .real => Prop

structure Validation (scope : ValidationScope) (Subject : Type u) where
  check : Subject → scope.Result

def Validation.require (condition : Bool) (issue : String) : ValidationScope.Result .model :=
  if condition then none else some issue
```

### Meaning

Model Validation checks declarations and reports a failed rule.
Real Validation states a condition on the instances or values governed by those declarations.
