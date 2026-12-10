## Summary

Instance Constraint Manifest

## Formal Manifest

```lean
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
