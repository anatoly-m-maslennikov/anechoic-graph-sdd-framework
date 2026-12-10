## Summary

IS_CONSTRAINT_FOR

## Meaning

Link a Population Constraint to the Model Node whose instances it checks.
The link is declared with the Constraint.

## Formal Manifest

```lean
def is_constraint_for : Relation where
  name := "IS_CONSTRAINT_FOR"
  endpoints := [
    { source := { level := .model_entities, allowed_types := ["PopulationConstraint"] }
      target := { level := .model_entities, allowed_types := ["Node"] } }
  ]
  definition := .ssot

def is_constraint_for_parent : ModelRelationFact :=
  relation_instance_parent is_constraint_for
```
