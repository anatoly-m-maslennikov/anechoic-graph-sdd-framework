---
Atom Family: SPEC
Atom ID: AN-S-5674
Context:
  Template: constraint_manifest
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

Population Constraint Manifest

## Formal Manifest

```lean
structure PopulationConstraint (Instance : Type) where
  name : String
  holds : List Instance → Prop
```

### Meaning

A Population Constraint checks instances together.
It can enforce uniqueness within selected groups.
