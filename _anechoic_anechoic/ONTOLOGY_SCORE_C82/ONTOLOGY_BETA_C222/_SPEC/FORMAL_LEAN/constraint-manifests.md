# Constraint Manifests

## Meaning

Model Constraints check declarations. Instance Constraints check one occurrence.
Population Constraints check a set of occurrences.

## Formal Manifest

```lean
inductive ConstraintScope where
  | model | instance | population
```

## Formal Validation

```lean
theorem constraint_scopes_are_distinct (same : ConstraintScope.model = .instance ∨
    ConstraintScope.model = .population ∨ ConstraintScope.instance = .population) : False := by
  rcases same with same | same | same <;> cases same
```
