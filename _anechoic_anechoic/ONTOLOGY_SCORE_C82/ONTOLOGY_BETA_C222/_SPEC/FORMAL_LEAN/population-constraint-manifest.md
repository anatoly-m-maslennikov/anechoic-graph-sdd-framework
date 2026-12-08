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
