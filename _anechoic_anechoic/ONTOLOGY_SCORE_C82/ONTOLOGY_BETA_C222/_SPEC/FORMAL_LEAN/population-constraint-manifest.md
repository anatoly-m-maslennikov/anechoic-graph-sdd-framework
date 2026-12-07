# Population Constraint Manifest

## Meaning

A Population Constraint checks instances together.
It can enforce uniqueness within selected groups.

## Formal Manifest

```lean
structure PopulationConstraint (Instance : Type) where
  name : String
  holds : List Instance → Prop
```

## Formal Validation

```lean
def population_constraint_validation {Instance : Type} :
    Validation .model (PopulationConstraint Instance) where
  check := fun constraint =>
    Validation.require (!constraint.name.trimAscii.isEmpty) "Population Constraint name must not be blank"
```
