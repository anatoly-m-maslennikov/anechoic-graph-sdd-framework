---
Atom Family: SPEC
Atom ID: AN-S-5752
Context:
  Template: validation_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
  IS_REPLACEMENT_FOR:
  - AN-S-5752@2
  - AN-S-5752@1
State:
  Status: active
  Version: 3
---

## Summary

Validation Declaration

## Formal Declaration

```lean
namespace Anechoic.Model

inductive ValidationScope where
  | model | real

abbrev ValidationScope.Result : ValidationScope → Type
  | .model => Option String
  | .real => Prop

structure Validation (scope : ValidationScope) (Subject : Type u) where
  check : Subject → scope.Result

def Validation.require (condition : Bool) (issue : String) : ValidationScope.Result .model :=
  if condition then none else some issue

end Anechoic.Model
```

### Meaning

Model Validation checks declarations and reports a failed rule.
Real Validation states a condition on the instances or values governed by those declarations.
