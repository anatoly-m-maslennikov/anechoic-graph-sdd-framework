---
Atom Family: SPEC
Atom ID: AN-S-5649
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C235
  IS_REPLACEMENT_FOR:
  - AN-S-5649@1
  - AN-S-5649@2
  - AN-S-5649@3
State:
  Status: archived
  Version: 4
---

## Summary

Instance Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5824
structure InstanceConstraint (Instance : Type) where
  name : String
  properties : List PropertyManifest
  holds : Instance → Prop
  uses_distinct_properties :
    2 ≤ properties.length ∧ (properties.map PropertyManifest.ref).Nodup := by decide
```

### Meaning

An Instance Constraint relates two or more distinct Properties of one instance.
A rule on one Property belongs in that Property Manifest.
