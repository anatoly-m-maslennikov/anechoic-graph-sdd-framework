---
Atom Family: SPEC
Atom ID: AN-S-5674
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5674@2
  - AN-S-5674@1
State:
  Status: active
  Version: 3
---

## Summary

Population Constraint Manifest

## Formal Manifest

```lean
namespace Anechoic.Model

structure PopulationConstraint (Instance : Type) where
  name : String
  holds : List Instance → Prop

end Anechoic.Model
```

### Meaning

A Population Constraint checks instances together.
It can enforce uniqueness within selected groups.
