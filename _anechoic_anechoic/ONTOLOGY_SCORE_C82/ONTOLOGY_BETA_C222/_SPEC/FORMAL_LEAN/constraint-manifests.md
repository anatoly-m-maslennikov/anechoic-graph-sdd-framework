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
