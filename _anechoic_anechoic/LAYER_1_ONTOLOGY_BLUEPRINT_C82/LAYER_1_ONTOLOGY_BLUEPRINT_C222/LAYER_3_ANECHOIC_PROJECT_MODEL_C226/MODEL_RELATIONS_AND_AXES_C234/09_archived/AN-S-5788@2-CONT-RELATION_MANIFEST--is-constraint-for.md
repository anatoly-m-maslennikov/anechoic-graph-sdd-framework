---
Atom Family: SPEC
Atom ID: AN-S-5788
Concern:
  Subject: IS_CONSTRAINT_FOR
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5788@1
State:
  Status: archived
  Version: 2
---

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
  relation_model_parent is_constraint_for
```
