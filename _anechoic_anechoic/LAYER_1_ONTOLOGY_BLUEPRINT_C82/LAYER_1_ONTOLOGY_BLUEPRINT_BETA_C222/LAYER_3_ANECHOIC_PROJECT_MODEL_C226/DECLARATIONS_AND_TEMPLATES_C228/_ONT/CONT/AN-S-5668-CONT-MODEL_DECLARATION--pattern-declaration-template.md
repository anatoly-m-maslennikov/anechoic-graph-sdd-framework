---
Atom Family: SPEC
Atom ID: AN-S-5668
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5668@2
  - AN-S-5668@1
State:
  Status: active
  Version: 3
---

## Summary

Pattern Declaration Template

## Meaning

A Pattern names a set of reusable rules.
The rule type defines what the Pattern applies to.

## Formal Declaration

```lean
namespace Anechoic.Model

structure PatternDeclaration (Rule : Type) where
  name : String
  rules : List Rule

end Anechoic.Model
```
